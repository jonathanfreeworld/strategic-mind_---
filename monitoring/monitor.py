import json
from datetime import datetime
from pathlib import Path

from agents import Agent, Runner, WebSearchTool, set_default_openai_client

from app.agents import client
from app.config import OPENAI_MODEL

BASE_DIR = Path(__file__).resolve().parent
WATCHLIST = BASE_DIR / "watchlist.json"

PROJECT_ROOT = BASE_DIR.parent
REPORT_DIR = PROJECT_ROOT / "records" / "monitoring"

set_default_openai_client(client)


def load_watchlist():
    with open(WATCHLIST, "r", encoding="utf-8") as f:
        return json.load(f)


def run_monitoring():
    watchlist = load_watchlist()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    prompt = f"""
당신은 STRATEGIC MIND의 시장 정보 분석가다.

다음 대상의 최신 변화를 조사하라.

감시 산업:
{watchlist["industries"]}

감시 기업:
{watchlist["companies"]}

감시 국가:
{watchlist["countries"]}

감시 주제:
{watchlist["topics"]}

다음 항목을 분석하라.

1. 최근 주요 변화
2. 시장 구조에 미치는 영향
3. 경쟁사에 미치는 영향
4. 신규 사업 기회
5. 잠재적인 위험
6. 조기 경보 신호
7. 다음 조사에서 확인할 사항

정보 기준일을 표시하고 출처를 제시하라.
사실과 추정을 구분하라.
확인되지 않은 변화는 사실처럼 보고하지 마라.
중요한 변화가 없으면 없다고 보고하라.
"""

    agent = Agent(
        name="STRATEGIC_MARKET_MONITOR",
        instructions="""
        시장 및 기업의 최신 변화를 분석한다.
        반드시 웹 검색을 사용한다.
        출처와 날짜를 구분하고
        전략적 영향을 분석한다.
        """,
        model=OPENAI_MODEL,
        tools=[WebSearchTool(search_context_size="high")],
    )

    result = Runner.run_sync(agent, prompt)

    report = str(result.final_output)

    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORT_DIR / f"monitor_{now}.md"

    path.write_text(report, encoding="utf-8")

    print("모니터링 완료")
    print("보고서 저장 위치:", path)

    return report


if __name__ == "__main__":
    run_monitoring()