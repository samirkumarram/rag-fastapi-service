import logging
import re
from uuid import uuid4

from fastapi import Request

from api.logging_config import request_id_context


logger = logging.getLogger(__name__)


async def request_id_middleware(request: Request, call_next):
    incoming_request_id = request.headers.get("X-Request-ID", "").strip()

    if re.fullmatch(r"[A-Za-z0-9._-]{1,128}", incoming_request_id):
        request_id = incoming_request_id
    else:
        request_id = str(uuid4())
    token = request_id_context.set(request_id)

    try:
        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
            },
        )

        return response

    except Exception:
        logger.exception(
            "Request failed",
            extra={
                "method": request.method,
                "path": request.url.path,
            },
        )
        raise

    finally:
        request_id_context.reset(token)