import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="🎵 노래 추천 서비스", page_icon="🎵", layout="centered")

# ── API Key: Streamlit Secrets 자동 로드, 없으면 사이드바 수동 입력 ──
def get_api_key():
    try:
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return st.session_state.get("manual_api_key", "")

with st.sidebar:
    st.header("⚙️ 설정")
    try:
        st.secrets["OPENAI_API_KEY"]
        st.success("🔑 API Key 자동 로드됨")
    except Exception:
        manual_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
        st.session_state["manual_api_key"] = manual_key
        st.caption("🔒 키는 저장되지 않으며 현재 세션에서만 사용됩니다.")

# ════════════════════════════════════════
# 1. 상단 챗봇
# ════════════════════════════════════════
st.title("🎵 나만의 노래 추천 서비스")
st.markdown("---")

st.subheader("💬 음악 챗봇")
st.caption("노래, 아티스트, 플레이리스트 등 음악에 관한 무엇이든 물어보세요!")

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "안녕하세요! 🎵 음악에 관한 무엇이든 물어보세요. 노래 추천, 아티스트 정보, 플레이리스트 구성 등 도와드릴게요!"}
    ]

# 대화 기록 출력
for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 입력창
if user_input := st.chat_input("예: 비 오는 날 듣기 좋은 재즈 추천해줘"):
    api_key = get_api_key()
    if not api_key:
        st.warning("API Key를 사이드바에서 입력해주세요.")
    else:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("생각 중..."):
                try:
                    client = OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "당신은 음악 전문 AI 어시스턴트입니다. "
                                    "노래 추천, 아티스트 정보, 플레이리스트 구성, 음악 장르 설명 등 "
                                    "음악에 관한 모든 질문에 친절하고 전문적으로 답변합니다. "
                                    "요즘 틱톡·인스타·유튜브 쇼츠에서 유행하는 바이럴 댄스 챌린지 곡에도 밝습니다. "
                                    "한국어로 대화합니다."
                                )
                            },
                            *[{"role": m["role"], "content": m["content"]}
                              for m in st.session_state.chat_messages],
                        ],
                        temperature=0.8,
                        max_tokens=1024,
                    )
                    answer = response.choices[0].message.content
                    st.markdown(answer)
                    st.session_state.chat_messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    err = str(e)
                    if "invalid_api_key" in err or "Incorrect API key" in err:
                        st.error("❌ API 키가 올바르지 않습니다.")
                    else:
                        st.error(f"❌ 오류: {err}")

if len(st.session_state.chat_messages) > 1:
    if st.button("🗑️ 대화 초기화", key="clear_chat"):
        st.session_state.chat_messages = [
            {"role": "assistant", "content": "안녕하세요! 🎵 음악에 관한 무엇이든 물어보세요. 노래 추천, 아티스트 정보, 플레이리스트 구성 등 도와드릴게요!"}
        ]
        st.rerun()

# ════════════════════════════════════════
# 2. 설문 기반 노래 추천
# ════════════════════════════════════════
st.markdown("---")
st.subheader("📋 설문으로 노래 추천받기")
st.caption("아래 설문을 작성하면 디기디기춤 트렌드 곡을 포함한 맞춤 플레이리스트를 추천해드려요!")

mood = st.selectbox(
    "1. 지금 기분이 어떤가요?",
    ["선택해주세요", "😄 신나고 활기차요", "😌 차분하고 여유로워요", "😢 슬프고 우울해요",
     "😤 화나고 스트레스받아요", "🥰 설레고 두근거려요", "😴 피곤하고 지쳐요"]
)

activity = st.selectbox(
    "2. 지금 무엇을 하고 있나요?",
    ["선택해주세요", "🏃 운동 중", "📚 공부 / 작업 중", "🚗 드라이브 중",
     "🛁 샤워 / 휴식 중", "🍽️ 식사 중", "😴 잠들기 전"]
)

genre = st.multiselect(
    "3. 좋아하는 장르를 선택하세요 (복수 선택 가능)",
    ["팝 (Pop)", "K-POP", "발라드", "힙합 / R&B", "재즈 / 보사노바",
     "클래식", "록 / 인디", "일렉트로닉 / EDM", "장르 무관"]
)

era = st.radio(
    "4. 선호하는 음악 시대는?",
    ["최신 곡 (2020년대)", "2010년대", "2000년대", "90년대 이전", "상관없어요"]
)

language = st.radio(
    "5. 선호하는 언어는?",
    ["한국어", "영어", "일본어", "언어 무관"]
)

extra = st.text_area(
    "6. 추가로 원하는 분위기나 요청사항이 있나요? (선택)",
    placeholder="예: 가사가 감성적인 곡, 비 오는 날 듣기 좋은 곡, 드라이브 할 때 신나는 곡 등"
)

st.markdown("---")

if st.button("🎶 노래 추천받기", use_container_width=True, type="primary"):
    api_key = get_api_key()
    if not api_key:
        st.error("API Key를 사이드바에서 입력해주세요.")
    elif mood == "선택해주세요" or activity == "선택해주세요":
        st.warning("기분과 현재 활동은 필수 항목입니다.")
    elif not genre:
        st.warning("좋아하는 장르를 하나 이상 선택해주세요.")
    else:
        with st.spinner("🎵 딱 맞는 노래를 찾고 있어요..."):
            try:
                client = OpenAI(api_key=api_key)
                genre_str = ", ".join(genre)
                prompt = f"""사용자의 설문 응답을 바탕으로 노래 5곡을 추천해주세요.

[최우선 조건 - 반드시 적용]
요즘 SNS(틱톡, 인스타 릴스, 유튜브 쇼츠)에서 유행하는 '디기디기춤' 스타일의 챌린지 댄스가 있는 곡을 우선적으로 추천해주세요.
디기디기춤이란 짧고 반복적인 리듬에 맞춰 손·발·몸통을 빠르게 움직이는 바이럴 댄스 트렌드를 말합니다.
이런 특징의 곡을 최대한 포함하되, 사용자의 설문 조건과도 부합하는 곡을 선택해주세요.

[설문 응답]
- 현재 기분: {mood}
- 현재 활동: {activity}
- 선호 장르: {genre_str}
- 선호 시대: {era}
- 선호 언어: {language}
- 추가 요청: {extra if extra else "없음"}

[출력 형식]
각 곡에 대해 다음 형식으로 작성해주세요:
번호. 곡명 - 아티스트
   💃 댄스 챌린지: (디기디기춤/바이럴 댄스 여부 및 유행 플랫폼 간략 설명)
   ▶ 추천 이유: (2~3문장으로 이 사용자에게 왜 이 곡이 잘 맞는지 설명)

마지막에 전체 추천 플레이리스트의 분위기를 한 줄로 요약해주세요."""

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "당신은 감성적이고 취향 분석에 뛰어난 음악 큐레이터입니다. 사용자의 현재 상태와 취향을 깊이 이해하고 최적의 노래를 추천해줍니다."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.8,
                )
                result = response.choices[0].message.content
                st.success("✅ 추천 완료!")
                st.subheader("🎼 맞춤 추천 플레이리스트")
                st.markdown(result)
                st.markdown("---")
                st.markdown("💡 **팁**: 유튜브, 스포티파이, 멜론 등에서 위 곡들을 검색해보세요!")

            except Exception as e:
                err = str(e)
                if "invalid_api_key" in err or "Incorrect API key" in err:
                    st.error("❌ API 키가 올바르지 않습니다.")
                elif "quota" in err.lower():
                    st.error("❌ API 사용량이 초과되었습니다.")
                else:
                    st.error(f"❌ 오류가 발생했습니다: {err}")
