"""Staged runner: the same pipeline, driven by an external orchestrator.

Instead of calling the model itself, this writes one prompt file per role and
waits for someone (a Claude Code session with subagents, a human, a script) to
write the matching JSON output. `advance()` ingests whatever outputs exist,
validates them against the role's schema, and writes the prompts for the next
stage. When every stage is complete it renders the report.

Pipelines (a session's `pipeline` field):

    quick   review (one agent, files read once, several angles)
    full    evidence -> panel (challenger + 2 panelists, no file access) -> judge [-> coach_post if asked]
    legacy  coach_pre -> panel (advocate, challenger, panelists) -> judge -> coach_post
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from .config import Config, Role
from .engine import Prompts, load_session, new_session, prompts_for, save_session
from .report import write_report
from .schemas import (
    AdvocateOutput,
    CallMeta,
    ChallengerOutput,
    FactsSheet,
    GradeReport,
    JudgeBrief,
    PanelistOutput,
    PanelistResult,
    QuickReview,
    Session,
    Storyline,
    StructureAnalysis,
    Usage,
)

PIPELINES = {
    "quick": ["review"],
    "full": ["evidence", "panel", "judge", "coach_post"],
    "legacy": ["coach_pre", "panel", "judge", "coach_post"],
}
STAGE_ORDER = PIPELINES["legacy"]  # kept for callers that predate pipelines
RISK_ROLE = "risk_compliance"
ORCHESTRATED_MODEL = "orchestrated"  # model is whoever runs the prompt files


@dataclass
class Pending:
    key: str
    role_name: str
    schema_name: str
    prompt_path: Path
    output_path: Path
    error: str | None = None


@dataclass
class StageReport:
    session_dir: Path
    stage: str | None
    pending: list[Pending] = field(default_factory=list)
    done: bool = False
    report_path: Path | None = None

    def format(self) -> str:
        lines = [f"SESSION {self.session_dir}"]
        if self.done:
            lines.append("DONE")
            lines.append(f"REPORT {self.report_path}")
            return "\n".join(lines)
        lines.append(f"STAGE {self.stage}: {len(self.pending)} pending")
        for p in self.pending:
            line = f"  {p.key} | {p.role_name} | prompt={p.prompt_path} | output={p.output_path}"
            if p.error:
                line += f" | INVALID: {p.error}"
            lines.append(line)
        return "\n".join(lines)


@dataclass
class _Expected:
    key: str
    role: Role
    schema: type[BaseModel]
    system: list[dict[str, Any]]
    user: str
    file_access: bool = True


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def init_session(
    cfg: Config,
    *,
    mode_id: str,
    input_text: str,
    worry: str | None = None,
    panel_ids: list[str] | None = None,
    context_paths: list[str] | None = None,
    answer_key: str | None = None,
    pipeline: str = "quick",
    storyline: bool = False,
) -> Path:
    mode = cfg.modes.get(mode_id)
    if mode is None:
        raise ValueError(f"Unknown mode '{mode_id}'. Available: {', '.join(cfg.modes)}")
    if pipeline not in PIPELINES:
        raise ValueError(f"Unknown pipeline '{pipeline}'. One of: {', '.join(PIPELINES)}")
    if pipeline == "quick" and mode.judge_schema != "JudgeBrief":
        pipeline = "full"  # grading needs the Judge and its sealed key; there is no quick grade
    session, _ = new_session(cfg, mode, input_text, worry, panel_ids, context_paths=context_paths, answer_key=answer_key,
                             pipeline=pipeline, storyline=storyline)
    return save_session(session, cfg.sessions_dir)


def advance(cfg: Config, session_dir: Path, *, skip: list[str] | None = None, until: str | None = None) -> StageReport:
    """Ingest outputs, write the next stage's prompts, or finish. `until` stops
    the pipeline after that stage (e.g. "judge" to skip the storyline pass)."""
    session = load_session(session_dir)
    prompts = prompts_for(cfg, session, inline_context=False)  # subagents read files themselves
    skip = set(skip or [])
    order = PIPELINES[session.pipeline]
    if until and until not in order:
        raise ValueError(f"unknown stage '{until}' for the {session.pipeline} pipeline; one of {', '.join(order)}")
    stages = order[: order.index(until) + 1] if until else order

    for stage in stages:
        panel_roles = [cfg.panelist(rid) for rid in session.panel_ids]  # the evidence pass may add one
        expected = _expected_for(stage, cfg, prompts, session, panel_roles)
        pending: list[Pending] = []
        stage_dir = session_dir / "stages" / stage
        for exp in expected:
            if _is_ingested(session, exp.key):
                continue
            out_path = stage_dir / f"{exp.key}.output.json"
            prompt_path = stage_dir / f"{exp.key}.prompt.md"
            if exp.key in skip:
                _record(session, exp, None, error="skipped by orchestrator")
                continue
            error = None
            if out_path.exists():
                try:
                    parsed = _parse_output(out_path, exp.schema)
                    _record(session, exp, parsed)
                    continue
                except (ValidationError, ValueError, json.JSONDecodeError) as e:
                    error = _short(str(e))
            stage_dir.mkdir(parents=True, exist_ok=True)
            prompt_path.write_text(_render_prompt(exp, out_path, has_context=bool(session.context_paths) and exp.file_access),
                                   encoding="utf-8")
            pending.append(Pending(exp.key, exp.role.name, exp.schema.__name__, prompt_path, out_path, error))
        if stage == "evidence":
            _maybe_add_risk(cfg, session)
        if stage == "panel":
            _finalize_panel(session, panel_roles)
        if pending:
            save_session(session, cfg.sessions_dir)
            return StageReport(session_dir=session_dir, stage=stage, pending=pending)

    save_session(session, cfg.sessions_dir)
    if prompts.grading:
        redact_answer_key(session_dir)
    report = write_report(session, session_dir)
    return StageReport(session_dir=session_dir, stage=None, done=True, report_path=report)


ANSWER_KEY_HEADER = "# Sealed answer key (only you see this; the analyst and the panel do not)"
REDACTED = "# Sealed answer key\n\n[redacted after grading; the key stays sealed under .rehearsal/scenarios/]"


def redact_answer_key(session_dir: Path) -> bool:
    """After a grade run, strip the decoded answer key from the Judge's prompt
    file so nothing readable is left in the session directory."""
    path = session_dir / "stages" / "judge" / "judge.prompt.md"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    start = text.find(ANSWER_KEY_HEADER)
    if start < 0:
        return False
    end = text.find("\n# Task", start)
    if end < 0:
        end = text.find("\n# SCHEMA", start)
    if end < 0:
        end = len(text)
    path.write_text(text[:start] + REDACTED + text[end:], encoding="utf-8")
    return True


# --------------------------------------------------------------------------- #
# Internals
# --------------------------------------------------------------------------- #


def _expected_for(stage: str, cfg: Config, prompts: Prompts, session: Session, panel_roles: list[Role]) -> list[_Expected]:
    # In the full pipeline only the evidence pass reads files; everyone after it works from the facts sheet.
    files = prompts.legacy
    if stage == "review":
        sys_, user = prompts.quick()
        return [_Expected("review", cfg.mechanism("quick_reviewer"), QuickReview, sys_, user)]
    if stage == "evidence":
        sys_, user = prompts.evidence()
        return [_Expected("evidence", cfg.mechanism("evidence"), FactsSheet, sys_, user)]
    if stage == "coach_pre":
        sys_, user = prompts.coach_pre()
        return [_Expected("coach_pre", cfg.mechanism("coach"), StructureAnalysis, sys_, user)]
    if stage == "panel":
        out: list[_Expected] = []
        if prompts.legacy:
            sys_, user = prompts.advocate(session.structure)
            out.append(_Expected("advocate", cfg.mechanism("advocate"), AdvocateOutput, sys_, user))
        sys_, user = prompts.challenger(session.structure, session.facts)
        out.append(_Expected("challenger", cfg.mechanism("challenger"), ChallengerOutput, sys_, user, files))
        for role in panel_roles:
            sys_, user = prompts.panelist(role, session.structure, session.facts)
            out.append(_Expected(role.id, role, PanelistOutput, sys_, user, files))
        return out
    if stage == "judge":
        sys_, user = prompts.judge(session, panel_roles)
        return [_Expected("judge", cfg.mechanism("judge"), prompts.judge_schema, sys_, user, files)]
    if stage == "coach_post":
        if prompts.grading or not (prompts.legacy or session.storyline_requested):
            return []  # no storyline pass in grade mode, and only on request in the full pipeline
        sys_, user = prompts.coach_post(session)
        return [_Expected("coach_post", cfg.mechanism("coach"), Storyline, sys_, user, files)]
    raise ValueError(stage)


def _maybe_add_risk(cfg: Config, session: Session) -> None:
    """Risk and compliance joins the full panel only when the recommendation
    changes what customers experience, as the evidence pass judged it."""
    if session.facts and session.facts.customer_impact and RISK_ROLE not in session.panel_ids and RISK_ROLE in cfg.roles:
        session.panel_ids.append(RISK_ROLE)


def _is_ingested(session: Session, key: str) -> bool:
    if key in session.errors:
        return True
    if key == "coach_pre":
        return session.structure is not None
    if key == "evidence":
        return session.facts is not None
    if key == "review":
        return session.quick is not None
    if key == "advocate":
        return session.advocate is not None
    if key == "challenger":
        return session.challenger is not None
    if key == "judge":
        return session.judge is not None or session.grade is not None
    if key == "coach_post":
        return session.storyline is not None
    return any(r.role_id == key and r.output is not None for r in session.panel)


def _record(session: Session, exp: _Expected, parsed: BaseModel | None, *, error: str | None = None) -> None:
    key = exp.key
    session.calls.append(CallMeta(role_id=key, model=ORCHESTRATED_MODEL, seconds=0.0, usage=Usage(), error=error))
    if error:
        session.errors[key] = error
    if key == "coach_pre":
        session.structure = parsed  # type: ignore[assignment]
    elif key == "evidence":
        session.facts = parsed  # type: ignore[assignment]
    elif key == "review":
        session.quick = parsed  # type: ignore[assignment]
    elif key == "advocate":
        session.advocate = parsed  # type: ignore[assignment]
    elif key == "challenger":
        session.challenger = parsed  # type: ignore[assignment]
    elif key == "judge":
        if isinstance(parsed, GradeReport):
            session.grade = parsed
        else:
            session.judge = parsed  # type: ignore[assignment]
    elif key == "coach_post":
        session.storyline = parsed  # type: ignore[assignment]
    else:
        session.panel = [r for r in session.panel if r.role_id != key]
        session.panel.append(PanelistResult(role_id=key, role_name=exp.role.name, output=parsed, error=error))  # type: ignore[arg-type]


def _finalize_panel(session: Session, panel_roles: list[Role]) -> None:
    order = {r.id: i for i, r in enumerate(panel_roles)}
    session.panel.sort(key=lambda r: order.get(r.role_id, 99))


def _parse_output(path: Path, schema: type[BaseModel]) -> BaseModel:
    text = path.read_text(encoding="utf-8").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    return schema.model_validate_json(text)


def _short(msg: str, limit: int = 600) -> str:
    msg = " ".join(msg.split())
    return msg if len(msg) <= limit else msg[: limit - 3] + "..."


def _render_prompt(exp: _Expected, out_path: Path, *, has_context: bool = False) -> str:
    system_text = "\n\n".join(str(b.get("text", "")) for b in exp.system)
    schema_json = json.dumps(exp.schema.model_json_schema(), indent=2, ensure_ascii=False)
    reading_rule = (
        "You may read the project files listed under '# Project files' in the USER section, and nothing else: "
        "never other roles' outputs or anything in the session directory. "
        if has_context else
        "Do not open any file other than this one: everything you may use is in the SYSTEM and USER sections. "
    )
    return (
        f"# How to respond\n\n"
        f"You are performing one role in a rehearsal. Read the SYSTEM and USER sections below and "
        f"respond by writing a single JSON object to this file:\n\n"
        f"    {out_path}\n\n"
        f"The JSON must validate against the SCHEMA section (schema name: {exp.schema.__name__}). "
        f"Write raw JSON only: no Markdown fences, no commentary, no fields outside the schema. "
        f"{reading_rule}"
        f"Do not reply in chat; the file is the only output.\n\n"
        f"# SYSTEM\n\n{system_text}\n\n"
        f"# USER\n\n{exp.user}\n\n"
        f"# SCHEMA\n\n```json\n{schema_json}\n```\n"
    )
