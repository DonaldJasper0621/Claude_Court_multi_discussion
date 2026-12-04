"""Quick and full pipelines (P2): who reads files, who joins, what the report shows. No network."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from rehearsal import schemas
from rehearsal.cli import main
from rehearsal.config import ASSETS, init_project, load_config
from rehearsal.engine import load_session
from rehearsal.llm import mock_instance
from rehearsal.staging import advance, init_session


@pytest.fixture
def project(tmp_path):
    proj = tmp_path / "proj"
    (proj / "analysis").mkdir(parents=True)
    (proj / "analysis" / "q1.sql").write_text("select vintage, avg(dpd30) from perf group by 1\n")
    return proj


@pytest.fixture
def cfg(project):
    return load_config(ASSETS, project=project)


def _answer(report, **overrides):
    for p in report.pending:
        obj = mock_instance(getattr(schemas, p.schema_name))
        for k, v in overrides.get(p.key, {}).items():
            setattr(obj, k, v)
        p.output_path.write_text(obj.model_dump_json())


def test_quick_review_is_one_agent_with_file_access(cfg, project):
    sdir = init_session(cfg, mode_id="review", input_text="Finding: vintage drives it.", context_paths=["analysis"])
    r = advance(cfg, sdir)
    assert r.stage == "review" and [p.key for p in r.pending] == ["review"]
    prompt = r.pending[0].prompt_path.read_text()
    assert "QuickReview" in prompt and "You may read the project files listed" in prompt
    assert str(project / "analysis") in prompt and "argue against yourself" in prompt
    _answer(r)
    r = advance(cfg, sdir)
    assert r.done
    s = load_session(sdir)
    assert s.pipeline == "quick" and s.quick and s.judge is None and s.structure is None and not s.panel
    html = r.report_path.read_text()
    assert "Quick review" in html and "The case for the draft as written" in html
    assert "Advocate vs Challenger" not in html and "Panel (" not in html


def test_full_pipeline_only_evidence_reads_files(cfg, project):
    sdir = init_session(cfg, mode_id="review", input_text="Finding: vintage drives it.", context_paths=["analysis"],
                        pipeline="full")
    r = advance(cfg, sdir)
    assert r.stage == "evidence" and [p.key for p in r.pending] == ["evidence"]
    ev_prompt = r.pending[0].prompt_path.read_text()
    assert "FactsSheet" in ev_prompt and str(project / "analysis") in ev_prompt and "EVIDENCE PASS" in ev_prompt
    _answer(r, evidence={"customer_impact": False})

    r = advance(cfg, sdir)
    assert r.stage == "panel"
    assert [p.key for p in r.pending] == ["challenger", *cfg.modes["review"].full_panel]
    for p in r.pending:
        text = p.prompt_path.read_text()
        assert "# Facts sheet (from the evidence pass" in text and "F" in text
        assert "# Project files" not in text and str(project / "analysis") not in text
        assert "Do not open any file other than this one" in text
        assert "Coach's structure analysis" not in text
    _answer(r)

    r = advance(cfg, sdir)
    assert r.stage == "judge"
    jp = r.pending[0].prompt_path.read_text()
    assert "# Facts sheet" in jp and "# Advocate" not in jp and "# Project files" not in jp
    assert "passes both tests" in jp  # the calibrated must-fix rule reaches the Judge
    _answer(r)

    r = advance(cfg, sdir)
    assert r.done, r.format()  # no storyline unless asked
    s = load_session(sdir)
    assert s.facts and s.judge and s.storyline is None and s.advocate is None
    html = r.report_path.read_text()
    assert "Facts sheet · evidence pass" in html and "<h2>Challenger</h2>" in html and "Pre-meeting brief" in html


def test_customer_impact_brings_in_risk(cfg):
    sdir = init_session(cfg, mode_id="review", input_text="Recommend raising limits for vintage X.", pipeline="full")
    r = advance(cfg, sdir)
    _answer(r, evidence={"customer_impact": True})
    r = advance(cfg, sdir)
    keys = [p.key for p in r.pending]
    assert keys[-1] == "risk_compliance" and len(keys) == 4
    assert load_session(sdir).panel_ids[-1] == "risk_compliance"


def test_full_pipeline_storyline_on_request(cfg):
    sdir = init_session(cfg, mode_id="preread", input_text="deck", pipeline="full", storyline=True)
    stages = []
    while True:
        r = advance(cfg, sdir)
        if r.done:
            break
        stages.append(r.stage)
        _answer(r)
    assert stages == ["evidence", "panel", "judge", "coach_post"]
    assert load_session(sdir).storyline is not None


def test_grade_runs_full_even_when_quick_is_asked(tmp_path):
    proj = tmp_path / "p"; proj.mkdir(); init_project(proj)
    cfg = load_config(proj / ".rehearsal")
    sdir = init_session(cfg, mode_id="grade", input_text="diagnosis", pipeline="quick")
    assert load_session(sdir).pipeline == "full"
    assert advance(cfg, sdir).stage == "evidence"


def test_project_copy_without_new_roles_falls_back_to_bundled(tmp_path):
    proj = tmp_path / "p"; proj.mkdir(); init_project(proj)
    for rid in ("evidence", "quick_reviewer"):
        (proj / ".rehearsal" / "roles" / "mechanism" / f"{rid}.md").unlink()
    cfg = load_config(proj / ".rehearsal")
    assert cfg.mechanism("evidence").path.is_relative_to(ASSETS)
    assert cfg.modes["review"].full_panel  # project modes.yaml without full_panel still gets one


def test_legacy_session_file_still_loads_and_advances(cfg):
    sdir = init_session(cfg, mode_id="method", input_text="plan", pipeline="legacy")
    data = json.loads((sdir / "session.json").read_text())
    for k in ("pipeline", "storyline_requested", "facts", "quick"):
        data.pop(k)  # what a pre-P2 session.json looks like
    (sdir / "session.json").write_text(json.dumps(data))
    assert load_session(sdir).pipeline == "legacy"
    assert advance(cfg, sdir).stage == "coach_pre"


def test_cli_stage_init_defaults_to_quick(project, monkeypatch, capsys):
    monkeypatch.chdir(project)
    monkeypatch.delenv("REHEARSAL_ROOT", raising=False)
    (project / "draft.md").write_text("Finding: it is the vintage.")
    assert main(["--root", str(ASSETS), "stage", "init", "-m", "review", "-i", "draft.md", "-c", "analysis"]) == 0
    out = capsys.readouterr().out
    assert "STAGE review: 1 pending" in out
    assert main(["--root", str(ASSETS), "stage", "init", "-m", "review", "-i", "draft.md", "--panel", "finance"]) == 2
