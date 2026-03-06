import logging
from os import popen
from sys import stdout

DEVICE_ID = (
    popen("cat /proc/cpuinfo | grep Serial | cut -d ':' -f 2 | cut -d ' ' -f 2")
    .readline()
    .replace("\n", "")
)


class Logger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        logging.basicConfig(
            level=logging.DEBUG,
            format="%(asctime)s.%(msecs)03d %(levelname)-8s %(message)s",
            handlers=[
                logging.FileHandler("app.log"),
                logging.StreamHandler(stdout),
            ],
        )

    def info(self, msg: str):
        self.logger.info(msg)

    def warning(self, msg: str):
        self.logger.warning(msg)

    def error(self, msg: str):
        self.logger.error(msg)

    def debug(self, msg: str):
        self.logger.debug(msg)

    def critical(self, msg: str):
        self.logger.critical(msg)


# exports
globalLogger = Logger("MainLogger")
