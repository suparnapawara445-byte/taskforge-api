import os

APP_NAME = os.getenv("APP_NAME", "TaskForge API")
DB_PATH = os.getenv("TASKFORGE_DB_PATH", "taskforge.db")
SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "development-only-secret-change-before-deployment",
)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)
