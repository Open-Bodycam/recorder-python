import re
from datetime import datetime

import pytest


@pytest.mark.unit
def test_get_output_path_uses_output_dir_and_ts_extension():
    from obc.MainRecorder import MainRecorder

    recorder = MainRecorder(camera=object(), output_dir="/tmp/loops", clip_length=30)

    output_path = recorder.get_output_path()

    assert output_path.startswith("/tmp/loops/")
    assert output_path.endswith(".ts")

    timestamp = output_path.removeprefix("/tmp/loops/").removesuffix(".ts")
    assert re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", timestamp)

    # Verify it is parseable ISO format timestamp.
    datetime.fromisoformat(timestamp)
