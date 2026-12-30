import asyncio

from agents import Runner

from app.agents import strategic_mind
from app.database import (
    initialize_database,
    save_decision,
    get_recent_decisions,
)


async def analyze(question):
    result = await Runner.run(
        strategic_mind,
        input=question,
        max_turns=20,
    )

    report = str(result.final_output)

    record_id = save_decision(
        question=question,
        analysis=report,
    )

    print("\n" + "=" * 60)
    print("STRATEGIC MIND ANALYSIS")
    print("=" * 60)
    print(report)
    print("\n기록 번호:", record_id)

    return report


def main():
    initialize_database()

    print("STRATEGIC MIND v0.1")
    print("종료하려면 exit를 입력하세요.")

    while True:
        question = input("\n분석할 내용을 입력하세요: ").strip()

        if question.lower() in ("exit", "quit"):
            break

        if question.lower() == "history":
            for record in get_recent_decisions():
                print(record)
            continue

        if not question:
            continue

        try:
            asyncio.run(analyze(question))
        except Exception as error:
            print("실행 오류:", error)


if __name__ == "__main__":
    main()