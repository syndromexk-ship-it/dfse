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
def show_tarot_modal(user_name, result_text, card_prompt_en):
    st.subheader(f"✨ {user_name}님의 점괘가 도착했습니다!")
    st.markdown("---")
    
    # 3-1. [이미지 일치율 극대화] Pollinations AI를 활용한 고화질 일러스트 생성
    art_style = "mystical tarot card art, flat vector illustration, colorful vibrant design, occult symbol"
    final_img_prompt = f"{card_prompt_en}, {art_style}"
    
    encoded_prompt = urllib.parse.quote(final_img_prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=400&height=500&nologo=true"
    
    # ⚠️ [안전장치] 좌우 컬럼을 명확하게 1:1.2 비율로 분할 지정합니다.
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

# 4. 사용자 입력 UI (⚠️ 에러 발생 부분 수정 완료)
with st.container(border=True):
    col1, col2 = st.columns([1, 2])  # ✅ 1:2 비율 인자를 명확하게 제공하여 TypeError 근절!
    with col1:
        name = st.text_input("이름 (또는 닉네임)", placeholder="예: 디자인노예 김창수")
    with col2:
        category = st.selectbox("고민 카테고리", ["학점 & 졸업전시", "취업 & 포트폴리오", "연애 & 인간관계", "금전 & 알바운", "기타 무근본 고민"])
    
    worry = st.text_area("고민이나 2027년 소원을 적어주세요!", placeholder="예: 이번 학기 무사히 졸업전시 마치고 좋은 회사 갈 수 있을까요?")
    submit_btn = st.button("🴴 타로 카드 뽑기 (Click!)", type="primary", use_container_width=True)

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
                
                # AI가 카드 본문과 이미지용 영어 프롬프트를 명확히 구분하도록 프롬프트 개량
                system_prompt = """
                너는 디자인 전공 학생들의 마음을 꿰뚫어 보는 유머러스하고 힙한 '무근본 AI 타로 마스터'야.
                사용자의 고민을 듣고, 세상에 없던 웃기고 기발한 타로 카드를 하나 지어내서 점괘를 봐줘.
                (예: '저장 안 한 포토샵 카드', '교수님의 빨간펜 카드', '무수정 시안의 늪 카드' 등)

                반드시 아래 양식을 정확하게 지켜서 대답해라. 텍스트 앞뒤에 불필요한 사족은 일체 생략해라.

                [IMAGE_PROMPT]: (여기에 타로 카드 일러스트에 들어갈 핵심 오브젝트들을 쉼표로 구분한 영어 키워드 3~4개만 적어줘. 예: broken software window, glowing key, hourglass, minimalist vector)
                
                ---
                
                ### 🃏 뽑힌 카드: [기발하고 웃긴 카드 이름]
                * **카드 설명:** 이 카드가 어떤 슬프거나 웃긴 상황인지 재치 있게 1~2줄로 묘사
                * **2027 운세 풀이:** 사용자의 고민에 대해 유머러스하면서도 감동을 주는 조언을 3~4줄로 풀이
                * **🎨 행운의 컬러 처방:** 행운의 색상 이름과 정확한 HEX 코드(예: #FF5733) 2가지를 추천해라.
                * **🍀 행운의 아이템:** 엉뚱하고 귀여운 소품 1가지 추천
                """
                
                user_message = f"이름: {name} / 카테고리: {category} / 고민: {worry}"
                
                completion = client.chat.completions.create(
                    model="openai/gpt-oss-20b", # 초고속 최신 안정화 모델
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    temperature=0.85,
                    max_tokens=1024,
                )
                
                raw_result = completion.choices[0].message.content.strip()
                
                # [안전 가드 추가] 더욱 견고해진 정규표현식 파싱
                image_prompt = "mystical tarot card"
                main_result = raw_result
                
                img_match = re.search(r"\[IMAGE_PROMPT\]:\s*(.*?)(?=\n|---|###|$)", raw_result, re.DOTALL)
                if img_match:
                    image_prompt = img_match.group(1).strip().replace("(", "").replace(")", "")
                    # 본문에서 이미지 프롬프트 파트를 지우고 깔끔하게 포맷팅
                    main_result = re.sub(r"\[IMAGE_PROMPT\]:.*?(?=---|###)", "", raw_result, flags=re.DOTALL).strip()
                    if main_result.startswith("---"):
                        main_result = main_result[3:].strip()
                
                # 팝업 모달 실행
                show_tarot_modal(name, main_result, image_prompt)
                
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
