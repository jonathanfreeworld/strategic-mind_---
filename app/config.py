import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv


# 프로젝트 루트
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 로컬 환경변수 로드
load_dotenv(PROJECT_ROOT / ".env")


def get_config(key, default=""):
    """
    Streamlit Cloud Secrets 우선 사용,
    없으면 환경변수에서 가져온다.
    """
    try:
        value = st.secrets.get(key, "")
    except Exception:
        value = ""

    if value:
        return value

    return os.getenv(key, default)


# API 설정
API_KEY = get_config("API_KEY")
BASE_URL = get_config("BASE_URL")
MODEL_NAME = get_config("MODEL_NAME")

# 기존 코드와 호환성 유지
OPENAI_MODEL = MODEL_NAME

# LangSmith 설정
LANGSMITH_API_KEY = get_config("LANGSMITH_API_KEY")

LANGSMITH_ENDPOINT = get_config(
    "LANGSMITH_ENDPOINT",
    "https://apac.api.smith.langchain.com"
)


# 필수 설정 검증
if not API_KEY:
    raise RuntimeError(
        "API_KEY가 없습니다. Streamlit Cloud Secrets를 확인하세요."
    )

if not BASE_URL:
    raise RuntimeError(
        "BASE_URL이 없습니다. Streamlit Cloud Secrets를 확인하세요."
    )

if not MODEL_NAME:
    raise RuntimeError(
        "MODEL_NAME이 없습니다. Streamlit Cloud Secrets를 확인하세요."
    )
