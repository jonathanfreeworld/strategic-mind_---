def main():
    from openai import OpenAI
    from app.config import API_KEY, BASE_URL, MODEL_NAME

    client = OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": "연결 테스트. OK라고 답해줘.",
            }
        ],
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()