FROM python:3.12.9-alpine3.21

RUN apk update && apk upgrade --no-cache && apk add --no-cache sqlite-libs=3.48.0-r4 krb5-libs libcrypto3 libssl3 xz-libs

RUN python -m pip install --upgrade pip==25.0.1 urllib3==2.5.0 setuptools==78.1.1
RUN python -m pip install poetry

COPY . /app
WORKDIR /app

RUN poetry config virtualenvs.create false && poetry install --no-root

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--log-level", "debug"]