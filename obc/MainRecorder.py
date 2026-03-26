from datetime import datetime
from os import path
from threading import Thread
from time import sleep

from picamera2.encoders import Quality
from picamera2.outputs import CircularOutput2, FfmpegOutput, SplittableOutput

from obc.Camera import Camera
from obc.Utils import globalLogger


class MainRecorder(Thread):
    def __init__(self, camera: Camera, output_dir: str, clip_length=30):
        super().__init__(name="MainRecorder")
        self.camera = camera
        self.clip_length = clip_length
        self.output_dir = output_dir
        globalLogger.info("MainRecorder has been set up.")

    def get_output_path(self):
        return f"{path.join(self.output_dir, datetime.now().isoformat(timespec='seconds'))}.ts"

    def start_splittable_recording(self):
        output = SplittableOutput(FfmpegOutput(self.get_output_path()))
        self.camera.start_recording(
            output=output,
            quality=Quality.HIGH,
        )
        while True:
            sleep(self.clip_length)
            output_path = self.get_output_path()
            globalLogger.debug(f"Creating new file {output_path}")
            output.split_output(FfmpegOutput(output_path))

    def start_circular_recording(self):
        output = CircularOutput2(buffer_duration_ms=2000)
        self.camera.start_recording(
            output=output,
            quality=Quality.HIGH,
        )
        output.open_output(FfmpegOutput(self.get_output_path()))
        while True:
            sleep(self.clip_length)
            output_path = self.get_output_path()
            globalLogger.debug(f"Creating new file {output_path}")
            output.close_output()
            output.open_output(FfmpegOutput(output_path))

    def run(self):
        globalLogger.info("MainRecorder started.")
        try:
            # self.start_splittable_recording()
            self.start_circular_recording()
        except KeyboardInterrupt:
            globalLogger.info("MainRecorder received KeyboardInterrupt.")
            self.stop()

    def stop(self):
        self.camera.stop_recording()
        globalLogger.info("MainRecorder stopped.")
