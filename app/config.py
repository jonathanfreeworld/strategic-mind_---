
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


def get_setting(secret_name, env_name=None, default=""):
    env_name = env_name or secret_name

    try:
        value = st.secrets.get(secret_name, "")
    except Exception:
        value = ""

    if value and str(value).strip():
        return str(value).strip()

    return os.getenv(env_name, default).strip()


# OpenAI API 설정
API_KEY = get_setting("OPENAI_API_KEY")
BASE_URL = get_setting("OPENAI_BASE_URL")
MODEL_NAME = get_setting(
    "OPENAI_MODEL",
    default="gpt-6-luna"
)

# 기존 코드 호환성
OPENAI_MODEL = MODEL_NAME

# LangSmith
LANGSMITH_API_KEY = get_setting("LANGSMITH_API_KEY")

LANGSMITH_ENDPOINT = get_setting(
    "LANGSMITH_ENDPOINT",
    default="https://apac.api.smith.langchain.com"
)

# 설정 검증
if not API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY가 없습니다. Streamlit Secrets를 확인하세요."
    )

if not BASE_URL:
    raise RuntimeError(
        "OPENAI_BASE_URL이 없습니다. Streamlit Secrets를 확인하세요."
    )

if not MODEL_NAME:
    raise RuntimeError(
        "OPENAI_MODEL이 없습니다. Streamlit Secrets를 확인하세요."
    )
