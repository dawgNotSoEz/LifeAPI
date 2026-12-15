from pathlib import Path
from unittest.mock import patch

import pytest

from scripts.deployment import start_desktop


def test_local_launcher(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    python = tmp_path / "pythonw.exe"
    python.touch()
    view = tmp_path / "apps/desktop/view.py"
    view.parent.mkdir(parents=True)
    view.touch()
    monkeypatch.setattr(start_desktop.sys, "executable", str(python))
    with patch.object(start_desktop, "find_spec", return_value=object()):
        monitor, viewer = start_desktop.commands(tmp_path, tmp_path, True)
        assert monitor == [str(python), "-m", "apps.windows-agent.agent", "--paused"]
        assert viewer == [str(python), "-m", "apps.desktop.view"]
        installed = tmp_path / "Programs/LifeAPI/LifeAPI.exe"
        installed.parent.mkdir(parents=True)
        installed.touch()
        assert start_desktop.commands(tmp_path, tmp_path, False)[0] == [str(installed)]
        view.unlink()
        with pytest.raises(SystemExit, match="Missing activity viewer"):
            start_desktop.commands(tmp_path, tmp_path, False)
