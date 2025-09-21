## eView Service Initialization Guide

Before proceeding with initializing the service, please create a `.env` file with the following mandatory variables:

## Mandatory Variables

- **DRIVERNAME**=postgresql+asyncpg
- **DATABASE_HOSTNAME**=localhost
- **DATABASE_USERNAME**=username
- **DATABASE_PASSWORD**=password
- **DATABASE_NAME**=speedtest
- **DATABASE_PORT**=5432
- **ACCESS_TOKEN_EXPIRE_MINUTES**=120
- **LDAP_SERVER**=ldap://localhost:1389

## Optional Variables
- **LOG_LEVEL**=DEBUG or INFO or WARNING or ERROR or CRITICAL (Default=DEBUG)

## Docker Deployment

To create a Docker image, navigate the folder in which Dockerfile is present and use the following command:

```bash
>> docker build -t eview-service:1.0 .
```

After creating the Docker image, run the container with the following command:

```bash
>> docker run -d -p 9000:8000 --env-file .env eview-service:1.0
```

## Local Deployment

Create a virtual environment using any package manager like conda or pyenv with python 3.12.0  
```bash
>> python --version
3.12.0
```

Install poetry

```bash
>> pip install poetry
```

Install required packages

```bash
>> poetry install
```

Run the server locally
```bash
>> poetry run fastapi dev --port 9000 main.py
```
