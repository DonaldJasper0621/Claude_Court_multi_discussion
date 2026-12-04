"""`rehearse` command line."""

from __future__ import annotations

import argparse
import asyncio
import sys
import webbrowser
from pathlib import Path

from . import __version__
from .config import ASSETS, Config, ConfigError, init_project, install_skills, load_config
from .debrief import append_to_log, debrief_from_file, format_log_entry, hit_rate, run_debrief
from .engine import Engine, load_session, save_session
from .llm import AnthropicLLM, MockLLM
from .report import write_report
from .staging import advance, init_session

CONFIDENTIALITY_NOTE = (
    "Reminder: input should be de-identified structure, logic and assumptions. "
    "No customer data, real figures, or verbatim internal documents."
)


def _err(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)


def _progress(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _read_input(spec: str) -> str:
    if spec == "-":
        return sys.stdin.read()
    path = Path(spec)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    return path.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- #
# Subcommands
# --------------------------------------------------------------------------- #


def _resolve_run_args(cfg: Config, args: argparse.Namespace) -> tuple[str, list[str] | None]:
    """Shared by `run` and `stage init`. Raises ValueError with a user message."""
    mode = cfg.modes.get(args.mode)
    if mode is None:
        raise ValueError(f"unknown mode '{args.mode}'. Available: {', '.join(cfg.modes)}")
    input_text = _read_input(args.input)
    if not input_text.strip():
        raise ValueError("input is empty")

    panel_ids: list[str] | None = None
    if args.panel:
        panel_ids = [p.strip() for p in args.panel.split(",") if p.strip()]
    if args.add:
        panel_ids = list(panel_ids or mode.panel)
        for extra in (p.strip() for p in args.add.split(",")):
            if extra and extra not in panel_ids:
                panel_ids.append(extra)
    try:
        for rid in panel_ids or []:
            cfg.panelist(rid)
    except ConfigError as e:
        raise ValueError(str(e)) from e

    if getattr(args, "language", None):
        cfg.output_language = args.language
    return input_text, panel_ids


def _context_paths(args: argparse.Namespace) -> list[str]:
    out: list[str] = []
    for item in getattr(args, "context", None) or []:
        out.extend(p.strip() for p in item.split(",") if p.strip())
    return out


def cmd_run(cfg: Config, args: argparse.Namespace) -> int:
    try:
        input_text, panel_ids = _resolve_run_args(cfg, args)
    except (ValueError, FileNotFoundError) as e:
        _err(str(e))
        return 2

    _progress(CONFIDENTIALITY_NOTE)
    if args.mock:
        llm = MockLLM()
        _progress("Mock mode: no model calls will be made.")
    else:
        try:
            llm = AnthropicLLM()
        except Exception as e:  # noqa: BLE001
            _err(f"could not create Anthropic client: {e}")
            return 1

    engine = Engine(cfg, llm, progress=_progress, mock=args.mock)
    session = asyncio.run(
        engine.run(mode_id=args.mode, input_text=input_text, worry=args.worry, panel_ids=panel_ids,
                   context_paths=_context_paths(args), answer_key=args.answer_key)
    )
    out_dir = save_session(session, cfg.sessions_dir)
    report = write_report(session, out_dir)

    if session.judge:
        _progress(f"\nVerdict: {session.judge.verdict.upper()} — {session.judge.headline}")
    if session.grade:
        _progress(f"\nScore: {session.grade.score_out_of_10}/10 — {session.grade.headline}")
    if session.errors:
        _progress(f"{len(session.errors)} role(s) failed: {', '.join(session.errors)}")
    print(out_dir)
    _progress(f"Report: {report}")
    if not args.no_open:
        webbrowser.open(report.resolve().as_uri())
    return 0 if not session.errors else 3


def cmd_modes(cfg: Config, _args: argparse.Namespace) -> int:
    for mode in cfg.modes.values():
        print(f"{mode.id:12s} {mode.title} — {mode.description}")
        print(f"{'':12s} full panel: challenger, {', '.join(mode.full_panel)} (+ risk_compliance if customers are affected)")
        print(f"{'':12s} legacy panel: {', '.join(mode.panel)}")
        print(f"{'':12s} input: {mode.input_hint}")
    return 0


def cmd_roles(cfg: Config, _args: argparse.Namespace) -> int:
    print("Mechanism (always present):")
    for rid in ("quick_reviewer", "evidence", "challenger", "judge", "coach", "advocate"):
        print(f"  {rid:22s} {cfg.mechanism(rid).name}")
    print("Panel (select with --panel / --add):")
    for role in cfg.panel_roles():
        print(f"  {role.id:22s} {role.name}")
    return 0


def cmd_debrief(cfg: Config, args: argparse.Namespace) -> int:
    path = Path(args.session)
    if not path.exists():
        candidate = cfg.sessions_dir / args.session
        if candidate.exists():
            path = candidate
        else:
            _err(f"session not found: {args.session}")
            return 2
    session = load_session(path)
    try:
        if args.from_file:
            debrief = debrief_from_file(session, Path(args.from_file))
        else:
            debrief = run_debrief(session)
    except (EOFError, KeyboardInterrupt):
        print("\naborted", file=sys.stderr)
        return 130
    except (ValueError, FileNotFoundError) as e:
        _err(str(e))
        return 2
    session.debrief = debrief
    session_dir = path if path.is_dir() else path.parent
    save_session(session, session_dir.parent)
    write_report(session, session_dir)
    append_to_log(cfg.path("debrief_log"), format_log_entry(session, debrief))
    asked, total = hit_rate(debrief)
    print(f"\nRecorded. Predicted questions asked: {asked}/{total}. "
          f"Unpredicted: {len(debrief.unpredicted)}. Appended to {cfg.path('debrief_log')}.")
    return 0


def cmd_sessions(cfg: Config, _args: argparse.Namespace) -> int:
    dirs = sorted(p for p in cfg.sessions_dir.iterdir() if p.is_dir()) if cfg.sessions_dir.exists() else []
    if not dirs:
        print("no sessions yet")
        return 0
    for d in dirs:
        try:
            s = load_session(d)
            verdict = s.judge.verdict if s.judge else "—"
            flag = " (debriefed)" if s.debrief else ""
            print(f"{d.name:36s} {verdict:7s} {s.judge.headline if s.judge else ''}{flag}")
        except Exception:  # noqa: BLE001
            print(f"{d.name:36s} (unreadable)")
    return 0


def cmd_profile(cfg: Config, _args: argparse.Namespace) -> int:
    print(cfg.path("profile"))
    return 0


def cmd_stage_init(cfg: Config, args: argparse.Namespace) -> int:
    try:
        input_text, panel_ids = _resolve_run_args(cfg, args)
    except (ValueError, FileNotFoundError) as e:
        _err(str(e))
        return 2
    if args.pipeline == "quick" and (args.panel or args.add):
        _err("--panel/--add apply to the full and legacy pipelines; the quick review is one agent")
        return 2
    try:
        session_dir = init_session(cfg, mode_id=args.mode, input_text=input_text, worry=args.worry, panel_ids=panel_ids,
                                   context_paths=_context_paths(args), answer_key=args.answer_key,
                                   pipeline=args.pipeline, storyline=args.storyline)
    except ValueError as e:
        _err(str(e))
        return 2
    print(advance(cfg, session_dir).format())
    return 0


def cmd_init(cfg: Config, args: argparse.Namespace) -> int:
    target = Path(args.directory).resolve()
    written = init_project(target, force=args.force)
    print(f"Initialized {target / '.rehearsal'} ({len(written)} files written)")
    print("Edit .rehearsal/profile/workplace.md and .rehearsal/roles/ to tune the panel for this project.")
    print("The /rehearse skill is in .claude/skills/. Commit both so every clone of this project has them.")
    return 0


def cmd_install_skills(cfg: Config, args: argparse.Namespace) -> int:
    written = install_skills(force=args.force)
    if written:
        for w in written:
            print(f"installed {w}")
    else:
        print("Skills already installed (use --force to overwrite).")
    return 0


def cmd_where(cfg: Config, _args: argparse.Namespace) -> int:
    print(f"config:   {cfg.base}{'  (bundled defaults)' if cfg.bundled else ''}")
    print(f"project:  {cfg.project}")
    print(f"sessions: {cfg.sessions_dir}")
    print(f"profile:  {cfg.path('profile')}")
    return 0


def cmd_stage_next(cfg: Config, args: argparse.Namespace) -> int:
    path = Path(args.session)
    if not path.exists():
        candidate = cfg.sessions_dir / args.session
        if not candidate.exists():
            _err(f"session not found: {args.session}")
            return 2
        path = candidate
    skip = [s.strip() for s in (args.skip or "").split(",") if s.strip()]
    try:
        report = advance(cfg, path, skip=skip, until=args.until)
    except ValueError as e:
        _err(str(e))
        return 2
    print(report.format())
    return 0


def _add_run_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("-m", "--mode", required=True, help="framing | method | preread | stakeholder | decide")
    p.add_argument("-i", "--input", required=True, help="Path to a Markdown/text file, or - for stdin.")
    p.add_argument("-w", "--worry", help="What you are most worried about, in a sentence.")
    p.add_argument("-p", "--panel", help="Comma-separated panel role ids; replaces the mode default.")
    p.add_argument("-a", "--add", help="Comma-separated panel role ids to add to the default.")
    p.add_argument("--language", help="Override output language (e.g. en, zh-TW).")
    p.add_argument("-c", "--context", action="append", help="Project files or directories the roles may consult (repeatable or comma-separated).")
    p.add_argument("--answer-key", help="Sealed answer key for grade mode (.b64 or plain text).")


# --------------------------------------------------------------------------- #
# Parser
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="rehearse",
        description="Pre-meeting rehearsal room: a simulated stakeholder panel for your decks, memos and decisions.",
    )
    p.add_argument("--version", action="version", version=f"rehearse {__version__}")
    p.add_argument("--root", type=Path, help="Directory holding config.yaml (default: nearest .rehearsal/, else bundled defaults).")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("run", help="Run a rehearsal by calling the model directly (needs credentials).")
    _add_run_args(r)
    r.add_argument("--mock", action="store_true", help="Run without calling the model (pipeline check).")
    r.add_argument("--no-open", action="store_true", help="Do not open the report in a browser.")
    r.set_defaults(func=cmd_run)

    st = sub.add_parser("stage", help="Staged run driven by an external orchestrator (e.g. Claude Code subagents).")
    st_sub = st.add_subparsers(dest="stage_command", required=True)
    si = st_sub.add_parser("init", help="Create a session and write the first stage's prompt files.")
    _add_run_args(si)
    si.add_argument("--pipeline", choices=["quick", "full", "legacy"], default="quick",
                    help="quick: one agent, several angles (default). full: evidence pass, challenger + 2 panelists, Judge. "
                         "legacy: the pre-P2 panel with Coach pre-pass. grade mode always runs full.")
    si.add_argument("--storyline", action="store_true", help="Full pipeline: add the Coach's storyline pass after the Judge.")
    si.set_defaults(func=cmd_stage_init)
    sn = st_sub.add_parser("next", help="Ingest written outputs, write the next stage's prompts, or render when done.")
    sn.add_argument("session", help="Session id or path.")
    sn.add_argument("--skip", help="Comma-separated role keys to mark as failed and move past.")
    sn.add_argument("--until", help="Stop after this stage (e.g. judge).")
    sn.set_defaults(func=cmd_stage_next)

    sub.add_parser("modes", help="List modes and their default panels.").set_defaults(func=cmd_modes)
    sub.add_parser("roles", help="List available roles.").set_defaults(func=cmd_roles)
    sub.add_parser("sessions", help="List past sessions.").set_defaults(func=cmd_sessions)
    sub.add_parser("profile", help="Print the path of the workplace profile.").set_defaults(func=cmd_profile)
    sub.add_parser("where", help="Show which config, project and sessions directory are in use.").set_defaults(func=cmd_where)

    ini = sub.add_parser("init", help="Set up a project: .rehearsal/ with editable defaults, plus the /rehearse skill.")
    ini.add_argument("directory", nargs="?", default=".", help="Project directory (default: current).")
    ini.add_argument("--force", action="store_true", help="Overwrite existing files.")
    ini.set_defaults(func=cmd_init)

    isk = sub.add_parser("install-skills", help="Install the bundled Claude Code skills at user level (~/.claude/skills).")
    isk.add_argument("--force", action="store_true")
    isk.set_defaults(func=cmd_install_skills)

    d = sub.add_parser("debrief", help="Record what was actually asked in the real meeting.")
    d.add_argument("session", help="Session id or path (directory or session.json).")
    d.add_argument("--from", dest="from_file", help="Non-interactive: JSON file with outcome_in_room, asked (indices), unpredicted, notes.")
    d.set_defaults(func=cmd_debrief)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = load_config(args.root)
    except ConfigError as e:
        _err(str(e))
        return 2
    return int(args.func(cfg, args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
