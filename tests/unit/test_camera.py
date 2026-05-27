from unittest.mock import Mock

import pytest


@pytest.mark.unit
def test_start_recording_wraps_string_output_with_ffmpeg_output():
    from obc.Camera import Camera
    from picamera2.encoders import Quality
    from picamera2.outputs import FfmpegOutput

    fake_camera_backend = Mock()

    camera = Camera.__new__(Camera)
    camera.camera = fake_camera_backend
    camera.encoder = object()

    camera.start_recording("/tmp/clip.ts", quality=Quality.HIGH)

    args, kwargs = fake_camera_backend.start_recording.call_args
    assert args[0] is camera.encoder
    assert isinstance(args[1], FfmpegOutput)
    assert args[1].path == "/tmp/clip.ts"
    assert kwargs["quality"] == Quality.HIGH


@pytest.mark.unit
def test_start_recording_keeps_output_object_passthrough():
    from obc.Camera import Camera
    from picamera2.outputs import Output

    fake_camera_backend = Mock()

    camera = Camera.__new__(Camera)
    camera.camera = fake_camera_backend
    camera.encoder = object()

    output_obj = Output()
    camera.start_recording(output_obj)

    args, kwargs = fake_camera_backend.start_recording.call_args
    assert args[0] is camera.encoder
    assert args[1] is output_obj
    assert "quality" in kwargs
