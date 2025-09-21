from contextlib import asynccontextmanager
from sys import prefix

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.api import router
from app.endpoints import usermanagement, usermanagementedit
from app.database import db_health_check
from app.endpoints.usermanagementtabs import teams, users
from config import config


@asynccontextmanager
async def startup_event(app: FastAPI):
    await db_health_check()
    yield


class SecurityHeaders(BaseHTTPMiddleware):
    async def dispatch(
            self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        response = await call_next(request)
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'none';"
        return response


app = FastAPI(lifespan=startup_event)

origins = config.ALLOWED_ORIGINS.split(',')

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["total_results", "page", "page_size"]
)

app.add_middleware(SecurityHeaders)


app.include_router(router)
app.include_router(usermanagement.router, prefix='/eview2-ws/api/v1')
app.include_router(usermanagementedit.router, prefix='/eview2-ws/api/v1')
app.include_router(teams.router, prefix='/eview2-ws/api/v1')
app.include_router(users.router, prefix='/eview2-ws/api/v1')



@app.get("/")
def root():
    return {"message": "Welcome to the eView application!"}
