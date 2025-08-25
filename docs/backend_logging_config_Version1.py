import logging
import logging.config
import os
from pathlib import Path

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = Path(os.getenv("LOG_DIR", "./logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOGGING_DICT = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "basic": {
            "format": "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            "datefmt": "%Y-%m-%dT%H:%M:%SZ"
        },
        "json": {
            "()": "logging.Formatter",
            "format": '{"ts":"%(asctime)s","lvl":"%(levelname)s","logger":"%(name)s","msg":"%(message)s","mod":"%(module)s","line":%(lineno)d}'
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "basic",
            "level": LOG_LEVEL
        },
        "file_app": {
            "class": "logging.FileHandler",
            "filename": str(LOG_DIR / "app.log"),
            "formatter": "basic",
            "level": LOG_LEVEL
        },
        "file_calibration": {
            "class": "logging.FileHandler",
            "filename": str(LOG_DIR / "calibration.log"),
            "formatter": "json",
            "level": LOG_LEVEL
        }
    },
    "loggers": {
        "uvicorn.error": {"level": LOG_LEVEL, "handlers": ["console"], "propagate": False},
        "uvicorn.access": {"level": LOG_LEVEL, "handlers": ["console"], "propagate": False},
        "calibration": {"level": LOG_LEVEL, "handlers": ["file_calibration", "console"], "propagate": False},
        "basis": {"level": LOG_LEVEL, "handlers": ["console"], "propagate": False},
        "cms": {"level": LOG_LEVEL, "handlers": ["console"], "propagate": False},
        "app": {"level": LOG_LEVEL, "handlers": ["console", "file_app"], "propagate": False}
    },
    "root": {
        "level": LOG_LEVEL,
        "handlers": ["console"]
    }
}

def configure_logging():
    logging.config.dictConfig(LOGGING_DICT)
    logging.getLogger("app").info("Logging configured (level=%s)", LOG_LEVEL)