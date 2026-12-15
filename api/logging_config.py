import json
import logging
from datetime import datetime, timezone
from contextvars import ContextVar


request_id_context: ContextVar[str] = ContextVar(
    "request_id",
    default="-",
)



class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": request_id_context.get(),
        }

        # Add HTTP request details when they are available.
        for field in ("method", "path", "status_code"):
            value = getattr(record, field, None)

            if value is not None:
                log_data[field] = value

        # Include exception details in server logs only.
        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


def configure_logging(log_level: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level.upper())