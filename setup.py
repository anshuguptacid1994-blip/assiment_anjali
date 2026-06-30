from setuptools import find_packages, setup

setup(
    name="document-access-grant-service",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.111.0",
        "uvicorn[standard]>=0.30.0",
        "sqlalchemy[asyncio]>=2.0.32",
        "asyncpg>=0.27.0",
        "alembic>=1.13.0",
        "pydantic>=2.7.0",
        "httpx>=0.27.0",
        "pytest>=8.3.0",
        "pytest-asyncio>=0.23.0",
    ],
)
