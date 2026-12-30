
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-6-luna")

# 기존 코드와의 호환성 유지
OPENAI_MODEL = MODEL_NAME

LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_ENDPOINT = os.getenv(
    "LANGSMITH_ENDPOINT",
    "https://apac.api.smith.langchain.com"
)

if not API_KEY:
    raise RuntimeError("API_KEY가 설정되지 않았습니다.")

if not BASE_URL:
    raise RuntimeError("BASE_URL이 설정되지 않았습니다.")
