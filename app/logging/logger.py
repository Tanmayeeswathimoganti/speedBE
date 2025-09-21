from app.logging.local_logging import MyLogger
from app.logging.local_logging import stack_trace

logger = MyLogger("eView-Service", "eview-service.log")
uvicorn_logger = MyLogger("uvicorn", "eview-service.log")
asgi_logger = MyLogger("asgi", "eview-service.log")