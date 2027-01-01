from pathlib import Path

import pytest

from research import controller_stage as stage


@pytest.fixture
def trial(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "한글 경로"
    monkeypatch.setattr(stage, "ROOT", root)
    folder = root / "local" / "diagnostics" / "lab-abcd1234"
    folder.mkdir(parents=True)
    for name in ("before.vnd", "trial.vnd"):
        (folder / name).write_bytes(b"sample")
    return folder / "trial.vnd"


def test_prepare_once(trial: Path) -> None:
    result = stage.prepare(trial)
    target = trial.with_name("trial-abcd1234.vnd")
    assert result["trial"] == str(target)
    assert trial.read_bytes() == target.read_bytes() == b"sample"
    commands = result["controller"]
    assert isinstance(commands, dict)
    assert commands["list"] == ["typeedit-ctl", "instance", "list"]
    assert commands["open_once"] == ["typeedit-ctl", "document", "open", str(target)]
    assert commands["env"] == {"TYPEEDIT_TRIAL_ROOT": str(trial.parent.parent)}
    assert commands["compare_after_save"] is None
    target.write_bytes(b"edited")
    with pytest.raises(FileExistsError):
        stage.prepare(trial)
    assert target.read_bytes() == b"edited"


def test_reject_unrelated_or_changed_file(trial: Path) -> None:
    with pytest.raises(ValueError):
        stage.prepare(trial.with_name("before.vnd"))
    trial.write_bytes(b"edited")
    with pytest.raises(ValueError):
        stage.prepare(trial)
    assert not trial.with_name("trial-abcd1234.vnd").exists()
