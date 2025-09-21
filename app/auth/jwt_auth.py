from datetime import UTC, datetime, timedelta
from app.database import logger
from app.logging.local_logging import stack_trace
from fastapi import HTTPException
from config import config
import jwt


def create_access_token(data: dict):
    try:
        to_encode = data.copy()
        expire = datetime.now(UTC) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, config.SECRET_KEY, algorithm=config.ALGORITHM)
        logger.info("access token is generated")
        return encoded_jwt
    except Exception as e:
        logger.error(f"Token encoding failed, Unexpected error during token generation: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=500, detail="Token encoding failed, Unexpected error during token generation")
