from pathlib import Path

import pytest


class _StopLoop(Exception):
    pass


@pytest.mark.unit
def test_loop_controller_removes_oldest_files_when_over_limit(tmp_path, monkeypatch):
    from obc.LoopController import LoopController
    import obc.LoopController as loop_module

    filenames = ["2024-01-01.ts", "2024-01-02.ts", "2024-01-03.ts", "2024-01-04.ts"]
    for name in filenames:
        (tmp_path / name).touch()

    removed = []

    def fake_remove(file_path):
        removed.append(Path(file_path).name)

    def fake_sleep(_seconds):
        raise _StopLoop

    monkeypatch.setattr(loop_module, "remove", fake_remove)
    monkeypatch.setattr(loop_module, "sleep", fake_sleep)

    controller = LoopController(str(tmp_path), loop_count=2)

    with pytest.raises(_StopLoop):
        controller.run()

    assert removed == ["2024-01-01.ts", "2024-01-02.ts"]
