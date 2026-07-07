import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

FORMATTER = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")


def configure_logging() -> None:
    app_log_path = LOG_DIR / "app.log"
    access_log_path = LOG_DIR / "access.log"

    app_logger = logging.getLogger("ai_error_fixer.app")
    access_logger = logging.getLogger("ai_error_fixer.access")

    for logger in (app_logger, access_logger):
        logger.setLevel(logging.INFO)
        logger.propagate = False

    if not any(isinstance(handler, logging.FileHandler) and getattr(handler, "baseFilename", None) == str(app_log_path) for handler in app_logger.handlers):
        app_file_handler = logging.FileHandler(app_log_path, encoding="utf-8")
        app_file_handler.setFormatter(FORMATTER)
        app_logger.addHandler(app_file_handler)

    if not any(isinstance(handler, logging.FileHandler) and getattr(handler, "baseFilename", None) == str(access_log_path) for handler in access_logger.handlers):
        access_file_handler = logging.FileHandler(access_log_path, encoding="utf-8")
        access_file_handler.setFormatter(FORMATTER)
        access_logger.addHandler(access_file_handler)


configure_logging()

app_logger = logging.getLogger("ai_error_fixer.app")
access_logger = logging.getLogger("ai_error_fixer.access")
