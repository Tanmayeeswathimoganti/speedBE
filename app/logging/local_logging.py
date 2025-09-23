import logging
from logging.handlers import RotatingFileHandler

from config import config
import traceback

stack_trace = traceback.format_exc()

log_level = config.LOG_LEVEL
level_map = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}


class MyLogger:
    def __init__(self, logger_name, log_file, level=level_map.get(log_level, logging.DEBUG), max_bytes=10240000, backup_count=10):
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(level)

        self.file_handler = RotatingFileHandler(log_file, maxBytes=max_bytes, backupCount=backup_count)
        self.file_handler.setLevel(level)

        formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
        self.file_handler.setFormatter(formatter)

        self.logger.addHandler(self.file_handler)

    def debug(self, msg):
        self.logger.debug(msg)

    def info(self, msg):
        self.logger.info(msg)

    def warning(self, msg):
        self.logger.warning(msg)

    def error(self, msg):
        self.logger.error(msg)

    def critical(self, msg):
        self.logger.critical(msg)

    def exception(self, msg):
        self.logger.exception(msg)
