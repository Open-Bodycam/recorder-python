import click
from picamera2.encoders import H264Encoder

from obc.Camera import Camera
from obc.LoopController import LoopController
from obc.MainRecorder import MainReocrder
from obc.Utils import globalLogger


@click.command()
@click.option("--clip-length", default=30)
@click.option("--clip-count", default=60)
@click.option("--loop-output-dir", default="./recordings/loops")
@click.option("--capture-width", default=2304)
@click.option("--capture-height", default=1296)
@click.option("--width", default=1280)
@click.option("--height", default=720)
@click.option("--fps", default=30.0)
@click.option("--bitrate", default=10000000)
@click.option("--capture-format", default="RGB888")
def main(
    clip_length: str,
    clip_count: str,
    loop_output_dir: str,
    width: int,
    capture_width: int,
    height: int,
    capture_height: int,
    fps: float,
    bitrate: int,
    capture_format: str,
):

    globalLogger.info("Starting...")

    camera = Camera(
        encoder=H264Encoder(bitrate=bitrate),
        sensor_size=(capture_width, capture_height),
        capture_format=capture_format,
        output_size=(width, height),
        framerate=fps,
    )

    loop_controller = LoopController(loop_output_dir, clip_count)
    loop_recorder = MainReocrder(camera, loop_output_dir, clip_length)

    loop_controller.start()
    loop_recorder.start()

    loop_controller.join()
    loop_recorder.join()

    globalLogger.info("Service stopped.")


if __name__ == "__main__":
    main()
