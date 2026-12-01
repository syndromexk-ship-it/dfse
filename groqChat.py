import streamlit as st
from groq import Groq
import re
import urllib.parse  # 프롬프트 한글/영문 인코딩용

# 1. 페이지 설정
st.set_page_config(page_title="2027 무근본 타로", page_icon="🔮", layout="centered")

st.title("🔮 2027 무근본 디자이너 타로점")
st.write("고민을 적어주시면, AI가 **가상의 타로 카드 이미지**와 **해석/행운 컬러**를 팝업으로 처방해 드립니다!")

# 2. API Key 보안 로드 (Secrets 또는 임시 입력)
groq_api_key = st.secrets.get("GROQ_API_KEY", "")
if not groq_api_key:
    with st.sidebar:
        groq_api_key = st.text_input("🔑 Groq API Key 입력", type="password")

# 3. [핵심 기능] 이미지가 추가된 타로 결과 모달(팝업) 정의
@st.dialog("🎴 당신을 위한 2027 타로 & 컬러 처방전")
def show_tarot_modal(user_name, result_text, card_name_en):
    st.subheader(f"✨ {user_name}님의 점괘가 도착했습니다!")
    st.markdown("---")
    
    # 3-1. [무료 이미지 생성 연동] Pollinations AI를 활용한 타로 카드 이미지 출력
    encoded_prompt = urllib.parse.quote(f"tarot card of {card_name_en}, mystical, vector art, flat design, colorful")
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=400&height=500&nologo=true"
    
    # 좌우 컬럼을 1:1.2 비율로 쪼갭니다.
    col_img, col_txt = st.columns([1, 1.2])
    
    with col_img:
        # 생성된 타로 카드를 좌측에 멋지게 렌더링
        st.image(image_url, caption="🔮 AI가 실시간으로 디자인한 타로 카드", use_container_width=True)
        
    with col_txt:
        # 점괘 텍스트 출력
        st.markdown(result_text)

    # 3-2. 텍스트 안의 HEX 컬러코드를 찾아 컬러칩 표시
    hex_codes = re.findall(r'#[0-9a-fA-F]{6}', result_text)
    if hex_codes:
        st.markdown("---")
        st.caption("🎨 **AI가 추출한 오늘의 행운 컬러칩**")
        cols = st.columns(len(hex_codes[:3]))
        for idx, color in enumerate(hex_codes[:3]):
            with cols[idx]:
                st.markdown(
                    f"<div style='background-color:{color}; height:50px; border-radius:8px; "
                    f"display:flex; align-items:center; justify-content:center; color:#fff; "
                    f"font-weight:bold; text-shadow: 0 1px 3px rgba(0,0,0,0.8);'>{color}</div>",
                    unsafe_allow_html=True
                )

    st.markdown("---")
    if st.button("🍀 행운을 받고 창 닫기", use_container_width=True):
        st.rerun()

# 4. 사용자 입력 UI (st.columns 인자 오류 수정 완료)
with st.container(border=True):
    col1, col2 = st.columns([1, 2])  # 👈 [1, 2] 비율 인자를 안전하게 명시했습니다!
    with col1:
        name = st.text_input("이름 (또는 닉네임)", placeholder="예: 디자인노예 김창수")
    with col2:
        category = st.selectbox("고민 카테고리", ["학점 & 졸업전시", "취업 & 포트폴리오", "연애 & 인간관계", "금전 & 알바운", "기타 무근본 고민"])
    
    worry = st.text_area("고민이나 2027년 소원을 적어주세요!", placeholder="예: 이번 학기 무사히 졸업전시 마치고 좋은 회사 갈 수 있을까요?")
    submit_btn = st.button("🎴 타로 카드 뽑기 (Click!)", type="primary", use_container_width=True)

# 5. 실행 로직
if submit_btn:
    if not groq_api_key:
        st.warning("⚠️ 먼저 API Key를 설정해 주세요!")
    elif not name or not worry:
        st.warning("⚠️ 이름과 고민 내용을 모두 적어주세요!")
    else:
        with st.spinner("🔮 우주의 기운과 픽셀을 모아 카드를 섞고 디자인하는 중..."):
            try:
                client = Groq(api_key=groq_api_key)
                
                # 이미지 생성을 위해 카드 이름(영어)을 따로 출력하도록 시스템 프롬프트 보강
                system_prompt = """
                너는 디자인 전공 학생들의 마음을 꿰뚫어 보는 유머러스하고 힙한 '무근본 AI 타로 마스터'야.
                사용자의 고민을 듣고, 세상에 없던 웃기고 기발한 타로 카드를 하나 지어내서 점괘를 봐줘.
                (예: '저장 안 한 포토샵 카드', '교수님의 빨간펜 카드', '무수정 시안의 늪 카드' 등)

                반드시 아래 양식(마크다운)으로만 대답해라. 다른 설명은 금지한다.
                
                [CARD_NAME_EN]: (이미지 생성을 위해 카드의 비주얼 컨셉을 영단어 3~4개로만 짧게 표현해라. 예: broken photoshop window, crying designer)
                
                ### 🃏 뽑힌 카드: [기발하고 웃긴 카드 이름]
                * **카드 설명:** 이 카드가 어떤 슬프거나 웃긴 상황인지 재치 있게 1~2줄로 묘사
                * **2027 운세 풀이:** 사용자의 고민에 대해 유머러스하면서도 감동을 주는 조언을 3~4줄로 풀이
                * **🎨 행운의 컬러 처방:** 행운의 색상 이름과 정확한 HEX 코드(예: #FF5733) 2가지를 추천해라.
                * **🍀 행운의 아이템:** 엉뚱하고 귀여운 소품 1가지 추천
                """
                
                user_message = f"이름: {name} / 카테고리: {category} / 고민: {worry}"
                
                completion = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    temperature=0.85,
                    max_tokens=1024,
                )
                
                raw_result = completion.choices[0].message.content.strip()
                
                # [CARD_NAME_EN] 파트와 본문 파트 분리 파싱
                card_name_en = "mystical tarot card"
                if "[CARD_NAME_EN]:" in raw_result:
                    parts = raw_result.split("[CARD_NAME_EN]:")
                    sub_parts = parts[1].split("###")
                    card_name_en = sub_parts[0].strip()
                    main_result = "###" + "###".join(sub_parts[1:])
                else:
                    main_result = raw_result
                
                # 팝업 모달 실행 (추출한 영어 프롬프트를 넘겨 이미지 생성 연동)
                show_tarot_modal(name, main_result, card_name_en)
                
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
