from datetime import datetime
from typing import Tuple

# cv2 alias
from cv2 import COLOR_BGRA2BGR as cv2_COLOR_BGRA2BGR
from cv2 import FONT_HERSHEY_SIMPLEX as cv2_FONT_HERSHEY_SIMPLEX
from cv2 import IMREAD_UNCHANGED as cv2_IMREAD_UNCHANGED
from cv2 import cvtColor as cv2_cvtColor
from cv2 import imread as cv2_imread
from cv2 import putText as cv2_putText
from cv2 import resize as cv2_resize
# other
from libcamera import controls
from numpy import uint8 as np_uint8
from picamera2 import CompletedRequest, MappedArray, Picamera2
from picamera2.encoders import Encoder, Quality
from picamera2.outputs import FfmpegOutput, Output

from obc.Utils import DEVICE_ID, globalLogger

LOGO_RES = 60
LOGO_POS = (5, 5)
LOGO = cv2_resize(
    cv2_imread("./assets/logo.png", cv2_IMREAD_UNCHANGED), (LOGO_RES, LOGO_RES)
)
LOGO_ALPHA = LOGO[:, :, 3] / 255.0
LOGO_ALPHA = LOGO_ALPHA[:, :, None]
LOGO = cv2_cvtColor(LOGO, cv2_COLOR_BGRA2BGR)


class Camera:
    def __init__(
        self,
        encoder: Encoder,
        sensor_size: Tuple[int],
        capture_format: str,
        output_size: Tuple[int],
        framerate: float,
    ):
        camera = Picamera2()
        camera.configure(
            camera.create_video_configuration(
                main={
                    "size": (output_size[0], output_size[1]),
                    "format": capture_format,
                },
                controls={
                    "NoiseReductionMode": controls.draft.NoiseReductionModeEnum.Fast,
                },
                sensor={"output_size": (sensor_size[0], sensor_size[1])},
                buffer_count=6,
            )
        )
        camera.pre_callback = Camera.stamp_time
        camera.video_configuration.controls.FrameRate = framerate
        self.camera = camera
        self.encoder = encoder
        globalLogger.info("Camera ready OwO")

    def start_recording(self, output: Output | str, quality: Quality = Quality.MEDIUM):
        if type(output) == "string":
            output = FfmpegOutput(output)

        self.camera.start_recording(
            self.encoder,
            output,
            quality=quality,
        )

    def stop_recording(self):
        if self.camera.is_open:
            self.camera.stop_recording()

    @staticmethod
    def stamp_time(request: CompletedRequest):
        timestamp = datetime.now().isoformat(timespec="seconds")
        with MappedArray(request, "main") as main_event:
            cv2_putText(
                main_event.array,
                timestamp,
                (60, 30),
                cv2_FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2,
            )

            cv2_putText(
                main_event.array,
                f"Open Bodycam {DEVICE_ID}",
                (60, 50),
                cv2_FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
            )

            logo_roi = main_event.array[
                LOGO_POS[0] : LOGO_POS[0] + LOGO_RES,
                LOGO_POS[1] : LOGO_POS[1] + LOGO_RES,
            ][:, :, :3]

            logo_roi[:] = (LOGO_ALPHA * LOGO + (1 - LOGO_ALPHA) * logo_roi).astype(
                np_uint8
            )
