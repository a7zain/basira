"""The CLI registry matches the package: every stage imports and is callable."""

import pytest

from basira import cli


@pytest.mark.parametrize("stage", cli.STAGES, ids=lambda s: s.name)
def test_stage_imports_and_is_callable(stage):
    assert callable(stage.load())


def test_stage_names_are_unique():
    names = [s.name for s in cli.STAGES]
    assert len(names) == len(set(names))


def test_every_pipeline_has_stages():
    for p in cli.PIPELINES:
        assert any(s.pipeline == p for s in cli.STAGES)


def test_list_runs(capsys):
    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "sar-detect" in out and "ndvi-hotspots" in out


def test_unknown_stage_exits():
    with pytest.raises(SystemExit):
        cli.main(["no-such-stage"])


def test_stage_receives_its_own_arguments(monkeypatch):
    seen = {}

    def fake():
        import sys
        seen["argv"] = sys.argv[1:]

    stage = cli.Stage("fake", "x:y", "sar", "")
    monkeypatch.setattr(cli.Stage, "load", lambda self: fake)
    cli._run_stage(stage, ["--threshold", "2.5"])
    assert seen["argv"] == ["--threshold", "2.5"]
