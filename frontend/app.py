import os
import html
from pathlib import Path

import requests
import streamlit as st

st.set_page_config(page_title="岡本組チャットボット", layout="wide")

# ベースパス
BASE_DIR = Path(__file__).resolve().parent

# APIのURL
# 公開環境で API_URL が設定されていればそれを使う
# なければ Render の公開URLを使う
API_URL = os.getenv("API_URL", "https://okamotogumichatbot.onrender.com")

# 画像パス
LOGO_PATH = BASE_DIR.parent / "img" / "ロゴ.png"
KISO_PATH = BASE_DIR.parent / "img" / "基礎.png"
TEKKO_PATH = BASE_DIR.parent / "img" / "鉄工.png"

# セッション
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# CSS
st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1600px;
    }

    h1, h2, h3 {
        color: #1f2a44;
        margin-bottom: 0.2rem;
    }

    .company-name {
        font-size: 28px;
        font-weight: 700;
        color: #111827;
        line-height: 1.3;
        margin-top: 50px;
        margin-left: -12px;
        margin-bottom: 20px;
    }

    .question-title {
        text-align: center;
        font-size: 24px;
        font-weight: 700;
        color: #111827;
        margin-top: 40px;
        margin-bottom: 20px;
    }

    div[data-testid="stTextInput"] input {
        height: 52px;
        border-radius: 10px;
        font-size: 18px;
    }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        height: 46px;
        border-radius: 10px;
        padding: 0 18px;
        font-size: 16px;
    }

    .chat-wrap {
        margin-top: 30px;
        max-width: 700px;
        margin-left: auto;
        margin-right: auto;
    }

    .chat-row-user {
        display: flex;
        justify-content: flex-end;
        margin: 10px 0;
    }

    .chat-row-bot {
        display: flex;
        justify-content: flex-start;
        margin: 10px 0;
    }

    .chat-bubble-user {
        background: #dbeafe;
        color: #111827;
        padding: 12px 16px;
        border-radius: 18px 18px 4px 18px;
        max-width: 80%;
        font-size: 16px;
        line-height: 1.6;
        word-break: break-word;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }

    .chat-bubble-bot {
        background: #f3f4f6;
        color: #111827;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 4px;
        max-width: 80%;
        font-size: 16px;
        line-height: 1.6;
        word-break: break-word;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }

    .chat-name {
        font-size: 12px;
        color: #6b7280;
        margin-bottom: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 3カラム
left_col, center_col, right_col = st.columns([1.2, 1.8, 1.2])

# 左
with left_col:
    logo_col1, logo_col2 = st.columns([1, 2])

    with logo_col1:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=140)
        else:
            st.warning("ロゴ画像が見つかりません。")

    with logo_col2:
        st.markdown(
            '<div class="company-name">株式会社岡本組<br>チャットボット</div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='height: 250px;'></div>", unsafe_allow_html=True)

    if KISO_PATH.exists():
        st.image(str(KISO_PATH), width=400)
    else:
        st.warning("基礎画像が見つかりません。")

# 中央
with center_col:
    st.markdown(
        '<div class="question-title">質問を入力してください</div>',
        unsafe_allow_html=True
    )

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input(
            "",
            placeholder="ここに入力",
            key="user_input",
            label_visibility="collapsed"
        )

        send_col, _ = st.columns([1, 5])
        with send_col:
            send = st.form_submit_button("送信")

    if send and user_input:
        st.session_state.chat_history.append(
            {"role": "user", "message": user_input}
        )

        try:
            response = requests.post(
                f"{API_URL}/chat",
                json={"question": user_input},
                timeout=60
            )

            if response.status_code == 200:
                answer = response.json().get("answer", "回答が取得できませんでした。")
            else:
                answer = f"エラー: {response.status_code}"

        except Exception as e:
            answer = f"接続エラー: {e}"

        st.session_state.chat_history.append(
            {
                "role": "bot",
                "message": answer
            }
        )

    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)

    for chat in st.session_state.chat_history:
        message = html.escape(chat["message"]).replace("\n", "<br>")

        if chat["role"] == "user":
            st.markdown(
                f"""
                <div class="chat-row-user">
                    <div>
                        <div class="chat-name" style="text-align:right;">あなた</div>
                        <div class="chat-bubble-user">{message}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div class="chat-row-bot">
                    <div>
                        <div class="chat-name">Bot</div>
                        <div class="chat-bubble-bot">{message}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("</div>", unsafe_allow_html=True)

# 右
with right_col:
    st.markdown("<div style='height: 400px;'></div>", unsafe_allow_html=True)
    col_space, col_img = st.columns([1, 3])

    with col_img:
        if TEKKO_PATH.exists():
            st.image(str(TEKKO_PATH), width=350)
        else:
            st.warning("鉄工画像が見つかりません。")