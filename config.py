import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from pydantic.types import SecretStr

basedir = os.path.abspath(os.path.dirname(__file__))


class DatabaseSettings(BaseSettings):
    DRIVERNAME: str
    DATABASE_HOSTNAME: str
    DATABASE_USERNAME: str
    DATABASE_PASSWORD: SecretStr
    DATABASE_NAME: str
    DATABASE_PORT: int
    SSL: Optional[str] = None

    class Config:
        env_file = ".env"
        extra = "ignore"


db_settings = DatabaseSettings()


class Config(BaseSettings):
    SECRET_KEY: str = Field('you-will-never-guess-this-haha')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    ALGORITHM: str = Field("HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30)
    LOG_LEVEL: str = Field("DEBUG")
    LDAP_SERVER: str
    LDAP_USER_DN: str = Field('cn={},ou=users,dc=example,dc=org')
    ALLOWED_ORIGINS: str = Field('http://localhost:80,http://localhost:3000')
    ENVIRONMENT: str = Field('TEST')
    LDAP_CERT: str = Field('uswin.cer')

    class Config:
        env_file = ".env"
        extra = "ignore"


config = Config()
