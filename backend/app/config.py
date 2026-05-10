import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./blogai.db")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
API_KEY = os.getenv("API_KEY", "blogai-dev-key-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
