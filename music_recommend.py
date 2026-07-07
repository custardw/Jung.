import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="🎵 노래 추천 서비스", page_icon="🎵", layout="centered")

st.title("🎵 나만의 노래 추천 서비스")
st.markdown("몇 가지 질문에 답하면 딱 맞는 노래를 추천해드려요!")

# OpenAI API Key 입력 (사이드바)
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    st.markdown("---")
    st.markdown("🔒 API 키는 저장되지 않으며, 현재 세션에서만 사용됩니다.")

st.markdown("---")

# 설문 문항
st.subheader("📋 설문 응답")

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
    if not api_key:
        st.error("왼쪽 사이드바에서 OpenAI API Key를 입력해주세요.")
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
                        {
                            "role": "system",
                            "content": "당신은 감성적이고 취향 분석에 뛰어난 음악 큐레이터입니다. 사용자의 현재 상태와 취향을 깊이 이해하고 최적의 노래를 추천해줍니다."
                        },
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
                error_msg = str(e)
                if "invalid_api_key" in error_msg or "Incorrect API key" in error_msg:
                    st.error("❌ API 키가 올바르지 않습니다. 다시 확인해주세요.")
                elif "quota" in error_msg.lower():
                    st.error("❌ API 사용량이 초과되었습니다.")
                else:
                    st.error(f"❌ 오류가 발생했습니다: {error_msg}")
