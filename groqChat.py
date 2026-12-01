import streamlit as st
from groq import Groq
import re

# 1. 페이지 설정
st.set_page_config(page_title="2027 무근본 타로", page_icon="🔮", layout="centered")

st.title("🔮 2027 무근본 디자이너 타로점")
st.write("고민을 적어주시면, AI 타로 마스터가 **세상에 없던 타로 카드**와 **행운의 컬러**를 팝업으로 처방해 드립니다!")

# 2. API Key 보안 로드 (Streamlit Secrets 또는 사이드바 입력 둘 다 지원)
groq_api_key = st.secrets.get("GROQ_API_KEY", "")
if not groq_api_key:
    with st.sidebar:
        groq_api_key = st.text_input("🔑 Groq API Key 입력", type="password")
        st.caption("Secrets 설정이 없을 때만 입력창이 나타납니다.")

# 3. [핵심 기능] 결과를 띄워줄 텍스트 모달(팝업) 정의
@st.dialog("🎴 당신을 위한 2027 타로 & 컬러 처방전")
def show_tarot_modal(user_name, result_text):
    st.subheader(f"✨ {user_name}님의 점괘가 도착했습니다!")
    st.markdown("---")
    
    # AI가 생성한 텍스트 출력
    st.markdown(result_text)
    
    # 텍스트 안에 포함된 HEX 컬러코드(#XXXXXX)를 자동으로 찾아서 예쁜 컬러칩으로 보여주기
    hex_codes = re.findall(r'#[0-9a-fA-F]{6}', result_text)
    if hex_codes:
        st.markdown("---")
        st.caption("🎨 **AI가 추출한 오늘의 행운 컬러칩**")
        cols = st.columns(len(hex_codes[:3])) # 최대 3개까지 표시
        for idx, color in enumerate(hex_codes[:3]):
            with cols[idx]:
                st.markdown(
                    f"<div style='background-color:{color}; height:60px; border-radius:8px; "
                    f"display:flex; align-items:center; justify-content:center; color:#fff; "
                    f"font-weight:bold; text-shadow: 0 1px 3px rgba(0,0,0,0.8);'>{color}</div>",
                    unsafe_allow_html=True
                )

    st.markdown("---")
    if st.button("🍀 행운을 받고 창 닫기", use_container_width=True):
        st.rerun()

# 4. 메인 화면 사용자 입력 폼
with st.container(border=True):
    col1, col2 = st.columns([1, 2])
    with col1:
        name = st.text_input("이름 (또는 닉네임)", placeholder="예: 야근요정 김창수")
    with col2:
        category = st.selectbox("고민 카테고리", ["학점 & 졸업전시", "취업 & 포트폴리오", "연애 & 인간관계", "금전 & 알바운", "기타 무근본 고민"])
    
    worry = st.text_area("현재 가장 큰 고민이나 2027년 소원을 적어주세요!", placeholder="예: 이번 기말 과제 무사히 끝내고 방학 때 놀러 갈 수 있을까요?")
    
    submit_btn = st.button("🎴 타로 카드 뽑기 (Click!)", type="primary", use_container_width=True)

# 5. 버튼 클릭 시 AI 호출 및 모달 실행
if submit_btn:
    if not groq_api_key:
        st.warning("⚠️ 먼저 API Key를 설정해 주세요!")
    elif not name or not worry:
        st.warning("⚠️ 이름과 고민 내용을 모두 적어주세요!")
    else:
        with st.spinner("🔮 우주의 기운과 픽셀을 모아 카드를 섞는 중입니다..."):
            try:
                client = Groq(api_key=groq_api_key)
                
                system_prompt = """
                너는 디자인 전공 학생들의 마음을 꿰뚫어 보는 유머러스하고 힙한 '무근본 AI 타로 마스터'야.
                사용자의 고민을 듣고, 세상에 없던 웃기고 기발한 타로 카드를 하나 지어내서 점괘를 봐줘.
                (예: '저장 안 한 포토샵 카드', '교수님의 빨간펜 카드', '무한 수정의 뫼비우스 카드', '갑분싸 폰트 깨짐 카드' 등)

                반드시 아래 양식(마크다운)으로만 대답해라:
                ### 🃏 뽑힌 카드: [기발하고 웃긴 카드 이름] (한 줄 상징 이모지 조합)
                * **카드 설명:** 이 카드가 어떤 상황인지 재치 있게 1~2줄로 묘사
                * **2027 운세 풀이:** 사용자의 고민에 대해 뼈를 때리면서도 따뜻한 위로와 현실적인 조언을 유머러스하게 3~4줄로 풀이
                * **🎨 행운의 컬러 처방:** 디자이너답게 이 운세를 개척해 줄 행운의 색상 이름과 정확한 HEX 코드(예: #FF5733) 2가지를 추천하고 이유를 덧붙여라.
                * **🍀 행운의 아이템:** 주변에서 쉽게 볼 수 있는 엉뚱하고 귀여운 행운 아이템 1가지 추천
                """
                
                user_message = f"이름: {name} / 카테고리: {category} / 고민: {worry}"
                
                completion = client.chat.completions.create(
                    model="openai/gpt-oss-20b", # 빠르고 안정적인 최신 기본 모델
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    temperature=0.85, # 창의적이고 웃긴 답변을 위해 온도를 살짝 높임
                    max_tokens=1024,
                )
                
                result = completion.choices[0].message.content.strip()
                
                # 결과 텍스트를 모달 팝업으로 띄우기!
                show_tarot_modal(name, result)
                
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
