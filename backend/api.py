import json
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from datetime import datetime

def log_interaction(question, answer, source=None, error=None):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "answer": answer,
        "source": source,
        "error": error
    }

    with open("chat_log.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


app = FastAPI()

# .env 読み込み
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)


class Query(BaseModel):
    question: str


# FAQ読み込み
def load_faq():
    faq_path = Path(__file__).resolve().parent.parent / "data" / "faq.json"
    with open(faq_path, "r", encoding="utf-8") as f:
        return json.load(f)


# TF-IDFで検索
def search_faq_tfidf(user_question, faq_data, threshold=0.2):
    faq_questions = [item["question"] for item in faq_data]

    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 3))
    faq_vectors = vectorizer.fit_transform(faq_questions)
    user_vector = vectorizer.transform([user_question])

    similarities = cosine_similarity(user_vector, faq_vectors)[0]

    best_index = similarities.argmax()
    best_score = similarities[best_index]

    # スコアが低い＝似てない → 見つからない
    if best_score < threshold:
        return None

    return faq_data[best_index]


@app.post("/chat")
def chat(query: Query):
    faq_data = load_faq()

    matched_faq = search_faq_tfidf(query.question, faq_data, threshold=0.1)

    if not matched_faq:
        answer = "情報が見つかりませんでした"   # ★追加
        log_interaction(query.question, answer, source="NONE")   # ★追加
        return {"answer": answer}

    system_prompt = """
あなたは岡本組の社内FAQアシスタントです。
必ず提供されたFAQの内容を根拠に回答してください。
FAQにないことは勝手に作らず、「情報が見つかりませんでした」と答えてください。
必ず次の形式で回答してください。

回答: ...
根拠: ...
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"質問: {query.question}\nFAQの質問: {matched_faq['question']}\nFAQの回答: {matched_faq['answer']}"
                }
            ]
        )

        answer = response.choices[0].message.content

        log_interaction(   # ★追加
            query.question,
            answer,
            source=matched_faq["question"]
        )

        return {"answer": answer}

    except Exception as e:
        print("エラー:", e)

        error_answer = "現在システムに問題が発生しています。しばらくしてから再度お試しください。"   # ★追加
        log_interaction(   # ★追加
            query.question,
            error_answer,
            source=matched_faq["question"],
            error=str(e)
        )

        return {"answer": error_answer}