import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.config import get_settings
import os

# Set test environment variables
os.environ["DATABASE_URL"] = "sqlite:///./test_royal_banquet.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-ci"
os.environ["DEBUG"] = "true"