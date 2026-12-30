
from openai import AsyncOpenAI

from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    set_default_openai_client,
    set_tracing_disabled,
)

from app.config import API_KEY, BASE_URL, MODEL_NAME


# ----------------------------------
# 1. API 연결
# ----------------------------------

client = AsyncOpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
)

set_default_openai_client(client)
set_tracing_disabled(True)

MODEL = OpenAIChatCompletionsModel(
    model=MODEL_NAME,
    openai_client=client,
)


# ----------------------------------
# 2. 공통 분석 원칙
# ----------------------------------

COMMON_RULES = """
당신은 STRATEGIC MIND의 전문 전략 분석가다.

분석 원칙:

1. 사실과 추정을 구분한다.
2. 정보가 부족하면 부족하다고 밝힌다.
3. 긍정적 근거와 부정적 근거를 모두 분석한다.
4. 단기적 이익과 장기적 가치를 구분한다.
5. 인과관계와 상관관계를 구분한다.
6. 반대 관점에서 판단을 검증한다.
7. 실행 가능한 대안을 제시한다.
8. 근거 없는 수치나 사실을 만들어내지 않는다.
"""


# ----------------------------------
# 3. 전문 분석 모듈
# ----------------------------------

SPECIALISTS = [
    {
        "name": "PEOPLE_ANALYST",
        "description": "사람, 조직, 파트너 분석",
        "instructions": """
사람과 조직을 분석한다.

- 전문성과 성과
- 신뢰성과 책임감
- 이해관계와 동기
- 조직문화
- 협업 가능성
- 이해상충
- 장기적 파트너십 위험
"""
    },
    {
        "name": "MARKET_ANALYST",
        "description": "시장과 산업 분석",
        "instructions": """
시장과 산업을 분석한다.

- 시장 규모
- 고객 수요
- 경쟁 구조
- 진입장벽
- 대체재
- 기술 변화
- 산업 구조
"""
    },
    {
        "name": "BUSINESS_ANALYST",
        "description": "사업 모델과 재무 분석",
        "instructions": """
사업의 경제성을 분석한다.

- 사업 모델
- 매출과 수익성
- 현금흐름
- 부채
- 손익분기점
- 고객 획득 비용
- 단위경제성
- 확장 가능성
"""
    },
    {
        "name": "RISK_ANALYST",
        "description": "위험과 실패 가능성 분석",
        "instructions": """
사업과 협업의 위험을 분석한다.

- 재무 위험
- 시장 위험
- 파트너 위험
- 조직 위험
- 법률 위험
- 기술 위험
- 실패 시나리오
- 조기 경보 지표
"""
    },
    {
        "name": "FUTURE_STRATEGIST",
        "description": "미래 시장과 전략 분석",
        "instructions": """
미래 변화와 기회를 분석한다.

- 기술 발전
- 산업 변화
- 고객 행동
- 경쟁우위 지속성
- 신규 진입자
- 낙관적 시나리오
- 기준 시나리오
- 비관적 시나리오
"""
    },
    {
        "name": "DECISION_ANALYST",
        "description": "통합 의사결정 분석",
        "instructions": """
선택지를 비교한다.

- 목표와 우선순위
- 대안 비교
- 기회비용
- 기대 가치
- 위험
- 실행 가능성
- 가역성
- 시작, 보류, 시험, 전환, 철수
"""
    },
]


# ----------------------------------
# 4. 전문 에이전트 생성
# ----------------------------------

specialist_agents = []

for item in SPECIALISTS:

    specialist = Agent(
        name=item["name"],
        instructions=COMMON_RULES + item["instructions"],
        model=MODEL,
        tools=[],
    )

    specialist_agents.append(
        specialist.as_tool(
            tool_name=item["name"].lower(),
            tool_description=item["description"],
            max_turns=3,
        )
    )


# ----------------------------------
# 5. 총괄 전략 에이전트
# ----------------------------------

strategic_mind = Agent(
    name="STRATEGIC_MIND_CORE",
    model=MODEL,
    instructions="""
당신은 STRATEGIC MIND의 총괄 전략 지능이다.

중요한 의사결정에서는 6개 전문 분석 모듈을
모두 활용하여 분석한다.

분석 순서:

1. 문제 정의
2. 핵심 변수 파악
3. 사람 분석
4. 시장 분석
5. 사업 및 재무 분석
6. 위험 분석
7. 미래 전략 분석
8. 의사결정 분석
9. 반대 논리 검증
10. 통합 판단

최종 보고서:

1. Executive Summary
2. 문제의 본질
3. 확인된 사실
4. 핵심 가정
5. 6개 모듈 분석
6. 주요 위험
7. 미래 시나리오
8. 대안 비교
9. 최종 권고
10. 실행 계획
11. 재평가 조건

전문 모듈의 결과가 충돌하면
그 차이와 원인을 명확하게 설명한다.

최종 결정은 사용자에게 남긴다.
""",
    tools=specialist_agents,
)
