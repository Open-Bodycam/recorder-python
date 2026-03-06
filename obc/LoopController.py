from os import listdir, path, remove
from threading import Thread
from time import sleep

from obc.Utils import globalLogger


class LoopController(Thread):
    def __init__(self, output_dir: str, loop_count: int = 10):
        super().__init__(name="LoopController")
        self.loop_count = loop_count
        self.output_dir = output_dir
        globalLogger.info("LoopController has been set up.")

    def run(self):
        globalLogger.info("LoopController started.")
        while True:
            files = listdir(self.output_dir)
            if len(files) > self.loop_count:
                files.sort()
                for i in range(0, len(files) - self.loop_count):
                    remove(path.join(self.output_dir, files[i]))

            sleep(10)
