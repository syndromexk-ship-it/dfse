import streamlit as st
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(page_title="Groq AI 디자인 챗봇", page_icon="💬", layout="centered")

st.title("💬 Groq AI 크리에이티브 챗봇")
st.caption("🚀 Powered by Groq LPU System | 홍익대학교 디자인 & 파이썬 코딩 멘토")

# 2. 고정 모델 설정
FIXED_MODEL = "qwen/qwen3.8-27b"

# 3. [보안 핵심] Secrets에서 API Key를 자동으로 안전하게 가져오기
# 로컬과 클라우드 배포 환경 양쪽 모두에서 st.secrets["GROQ_API_KEY"]를 감지합니다.
if "GROQ_API_KEY" in st.secrets:
    groq_api_key = st.secrets["GROQ_API_KEY"]
else:
    # 혹시 세팅이 안 된 경우 사용자에게 에러 대신 친절한 가이드 표시
    st.error("🔑 API Key가 설정되지 않았습니다. 사이드바 혹은 Secrets 설정을 확인해 주세요.")
    st.info("💡 로컬 환경인 경우: `.streamlit/secrets.toml` 파일에 `GROQ_API_KEY = '내_키'`를 작성하세요.")
    st.info("💡 스트림릿 클라우드인 경우: [Manage App] -> [Settings] -> [Secrets]에 키를 입력하세요.")
    st.stop()

# 4. 사이드바 설정 (API Key 입력창 제거됨 🔐)
with st.sidebar:
    st.header("⚙️ 환경 설정")
    st.text_input("사용 중인 AI 모델", value=FIXED_MODEL, disabled=True)
    st.success("🔑 API Key가 Secrets를 통해 안전하게 연결되었습니다.")
    
    st.markdown("---")
    st.header("🎭 AI 페르소나 설정")
    system_prompt = st.text_area(
        "AI의 역할을 정의해 보세요:",
        value=(
            "너는 홍익대학교 디자인 전공 학생들을 돕는 친절하고 창의적인 'AI 디자인 & 파이썬 멘토'야. "
            "시각 디자인, 컬러 팔레트, 타이포그래피, UI/UX 아이디어뿐만 아니라 "
            "디자인을 구현하기 위한 파이썬 코드도 알기 쉽게 설명해 줘."
        ),
        height=150
    )
    
    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 5. 대화 기록(Session State) 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요! 디자인 아이디어 브레인스토밍부터 파이썬 코드 작성까지 무엇이든 물어보세요. 어떤 작업을 도와드릴까요? 🎨"
        }
    ]

# 6. 화면에 기존 대화 기록 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 7. 사용자 채팅 입력 및 AI 응답 처리
if prompt := st.chat_input("메시지를 입력하세요..."):
    # 7-1. 사용자 메시지 화면 표시 및 세션 저장
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 7-2. Groq API 호출하여 AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner("생각하는 중..."):
            try:
                # 안전하게 확보한 키로 Groq 클라이언트 실행
                client = Groq(api_key=groq_api_key)
                
                # 시스템 프롬프트 + 이전 대화 내역 결합
                api_messages = [{"role": "system", "content": system_prompt}]
                for m in st.session_state.messages:
                    api_messages.append({"role": m["role"], "content": m["content"]})
                
                # Qwen 3.8 27B 모델 호출
                completion = client.chat.completions.create(
                    model=FIXED_MODEL,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=2048,
                )
                
                clean_response = completion.choices[0].message.content.strip()

                # 최종 응답 출력 및 세션에 저장
                st.markdown(clean_response)
                st.session_state.messages.append({"role": "assistant", "content": clean_response})

            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
