import streamlit as st
import json, os, base64
from datetime import datetime

# ------------------ 기본 설정 ------------------
st.set_page_config(page_title="ABLE", layout="centered")

DATA_PATH = "data"
ASSETS = "assets"
os.makedirs(DATA_PATH, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)

COMMUNITY = f"{DATA_PATH}/community.json"
CHAT = f"{DATA_PATH}/chat.json"
NOTICE = f"{DATA_PATH}/notice.json"

# ------------------ 초기 파일 생성 ------------------
def init_file(path, default):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f)

init_file(COMMUNITY, [])
init_file(CHAT, {"group": []})
init_file(NOTICE, [])

# ------------------ 고정 계정 ------------------
ACCOUNTS = {
    "ABLE": {"pw": "ABLE", "role": "admin"},
    "FAN": {"pw": "FAN", "role": "fan"}
}

MEMBERS = ["하영", "희수", "다온", "예령", "이룸"]

# ------------------ CSS ------------------
st.markdown("""
<style>
body {background:#FFFFFF;}
.stButton>button {
    border-radius:20px;
    border:1px solid #EAEAEA;
    background:white;
}
.chat-bubble-right {
    background:#F5F5F7;
    padding:10px 15px;
    border-radius:20px;
    margin:5px;
    text-align:right;
}
.chat-bubble-left {
    background:#FFFFFF;
    border:1px solid #EEEEEE;
    padding:10px 15px;
    border-radius:20px;
    margin:5px;
}
.small-text {font-size:12px; color:gray;}
</style>
""", unsafe_allow_html=True)

# ------------------ 로그인 ------------------
if "login" not in st.session_state:
    st.session_state.login = False
if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.login:
    st.title("< ABLE >")
    id_input = st.text_input("ID")
    pw_input = st.text_input("Password", type="password")

    if st.button("Login"):
        if id_input in ACCOUNTS and ACCOUNTS[id_input]["pw"] == pw_input:
            st.session_state.login = True
            st.session_state.user = id_input
            st.rerun()
        else:
            st.error("로그인 실패")
    st.stop()

# ------------------ 탭 ------------------
tabs = st.tabs(["홈", "커뮤니티", "채팅", "공지", "설정"])

# ================= 홈 =================
with tabs[0]:
    st.title("🤍 ABLE")

    if st.session_state.user == "ABLE":
        uploaded = st.file_uploader("사진 업로드", type=["png","jpg"])
        if uploaded:
            with open(f"{ASSETS}/latest.png", "wb") as f:
                f.write(uploaded.read())
            st.success("업로드 완료")

    if os.path.exists(f"{ASSETS}/latest.png"):
        st.image(f"{ASSETS}/latest.png", use_column_width=True)

# ================= 커뮤니티 =================
with tabs[1]:
    st.title("커뮤니티")

    data = json.load(open(COMMUNITY, encoding="utf-8"))

    if st.session_state.user == "ABLE":
        title = st.text_input("제목")
        content = st.text_area("내용")
        img = st.file_uploader("사진", type=["png","jpg"], key="cimg")
        if st.button("게시"):
            post = {
                "title": title,
                "content": content,
                "comments": []
            }
            data.append(post)
            json.dump(data, open(COMMUNITY,"w",encoding="utf-8"), ensure_ascii=False)
            st.rerun()

    for i, post in enumerate(data):
        if st.button(post["title"], key=i):
            st.session_state.post_view = i

    if "post_view" in st.session_state:
        post = data[st.session_state.post_view]
        st.subheader(post["title"])
        st.write(post["content"])

        for c in post["comments"]:
            st.write("💬", c)

        new_comment = st.text_input("댓글 입력")
        if st.button("댓글 작성"):
            post["comments"].append(new_comment)
            json.dump(data, open(COMMUNITY,"w",encoding="utf-8"), ensure_ascii=False)
            st.rerun()

# ================= 채팅 =================
with tabs[2]:
    st.title("< ABLE > 5인 단체방")

    if "view" not in st.session_state:
        st.session_state.view = 0

    cols = st.columns(5)
    for i, m in enumerate(MEMBERS):
        if cols[i].button(f"{i+1} 시점"):
            st.session_state.view = i

    st.write(f"현재 시점: {MEMBERS[st.session_state.view]}")

    chat_data = json.load(open(CHAT, encoding="utf-8"))

    for msg in chat_data["group"]:
        sender = msg["sender"]
        text = msg["text"]

        if sender == MEMBERS[st.session_state.view]:
            st.markdown(f"<div class='chat-bubble-right'>{text}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-bubble-left'><b>{sender}</b><br>{text}</div>", unsafe_allow_html=True)

    msg_input = st.text_input("메시지 입력")
    if st.button("전송"):
        chat_data["group"].append({
            "sender": MEMBERS[st.session_state.view],
            "text": msg_input
        })
        json.dump(chat_data, open(CHAT,"w",encoding="utf-8"), ensure_ascii=False)
        st.rerun()

# ================= 공지 =================
with tabs[3]:
    st.title("공지")

    notice = json.load(open(NOTICE, encoding="utf-8"))

    if st.session_state.user == "ABLE":
        if st.button("공지 올리기"):
            st.session_state.notice_popup = True

    if "notice_popup" in st.session_state and st.session_state.notice_popup:
        with st.form("notice_form"):
            n_title = st.text_input("제목")
            n_content = st.text_area("내용")
            submit = st.form_submit_button("등록")
            if submit:
                notice.append({"title":n_title,"content":n_content})
                json.dump(notice, open(NOTICE,"w",encoding="utf-8"), ensure_ascii=False)
                st.session_state.notice_popup = False
                st.rerun()

    for n in notice:
        if st.button("▶ "+n["title"]):
            st.info(n["content"])

# ================= 설정 =================
with tabs[4]:
    if st.session_state.user != "ABLE":
        st.warning("관리자만 접근 가능")
    else:
        st.title("관리자 설정")

        if st.button("채팅 초기화"):
            json.dump({"group":[]}, open(CHAT,"w",encoding="utf-8"))
            st.success("초기화 완료")

        if st.button("로그아웃"):
            st.session_state.login = False
            st.rerun()
