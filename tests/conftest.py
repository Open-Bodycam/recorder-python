import sys
import types

import numpy as np
import pytest


@pytest.fixture(autouse=True)
def fake_camera_stack(monkeypatch):
    """Provide fake camera/OpenCV modules so unit tests run off Raspberry Pi."""

    fake_cv2 = types.ModuleType("cv2")
    fake_cv2.COLOR_BGRA2BGR = 1
    fake_cv2.FONT_HERSHEY_SIMPLEX = 0
    fake_cv2.IMREAD_UNCHANGED = -1

    def imread(_path, _flag):
        return np.zeros((60, 60, 4), dtype=np.uint8)

    def resize(_img, size):
        return np.zeros((size[1], size[0], 4), dtype=np.uint8)

    def cvtColor(img, _code):
        return img[:, :, :3]

    def putText(*_args, **_kwargs):
        return None

    fake_cv2.imread = imread
    fake_cv2.resize = resize
    fake_cv2.cvtColor = cvtColor
    fake_cv2.putText = putText

    fake_libcamera = types.ModuleType("libcamera")
    fake_libcamera.controls = types.SimpleNamespace(
        draft=types.SimpleNamespace(
            NoiseReductionModeEnum=types.SimpleNamespace(Fast="Fast")
        )
    )

    fake_picamera2 = types.ModuleType("picamera2")

    class CompletedRequest:
        pass

    class MappedArray:
        def __init__(self, _request, _name):
            self.array = np.zeros((80, 80, 3), dtype=np.uint8)

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    class Picamera2:
        def __init__(self):
            self.video_configuration = types.SimpleNamespace(
                controls=types.SimpleNamespace(FrameRate=0)
            )
            self.is_open = True

        def create_video_configuration(self, **kwargs):
            return kwargs

        def configure(self, _cfg):
            return None

        def start_recording(self, *_args, **_kwargs):
            return None

        def stop_recording(self):
            return None

    fake_picamera2.CompletedRequest = CompletedRequest
    fake_picamera2.MappedArray = MappedArray
    fake_picamera2.Picamera2 = Picamera2

    fake_encoders = types.ModuleType("picamera2.encoders")

    class Encoder:
        pass

    class Quality:
        MEDIUM = "MEDIUM"
        HIGH = "HIGH"

    class H264Encoder:
        def __init__(self, bitrate):
            self.bitrate = bitrate

    fake_encoders.Encoder = Encoder
    fake_encoders.Quality = Quality
    fake_encoders.H264Encoder = H264Encoder

    fake_outputs = types.ModuleType("picamera2.outputs")

    class Output:
        pass

    class FfmpegOutput(Output):
        def __init__(self, path):
            self.path = path

    class CircularOutput2(Output):
        def __init__(self, buffer_duration_ms):
            self.buffer_duration_ms = buffer_duration_ms

        def open_output(self, _output):
            return None

        def close_output(self):
            return None

    class SplittableOutput(Output):
        def __init__(self, output):
            self.output = output

        def split_output(self, _output):
            return None

    fake_outputs.Output = Output
    fake_outputs.FfmpegOutput = FfmpegOutput
    fake_outputs.CircularOutput2 = CircularOutput2
    fake_outputs.SplittableOutput = SplittableOutput

    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)
    monkeypatch.setitem(sys.modules, "libcamera", fake_libcamera)
    monkeypatch.setitem(sys.modules, "picamera2", fake_picamera2)
    monkeypatch.setitem(sys.modules, "picamera2.encoders", fake_encoders)
    monkeypatch.setitem(sys.modules, "picamera2.outputs", fake_outputs)
