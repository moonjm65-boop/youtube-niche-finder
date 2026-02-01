import streamlit as st
import time
import json
import google.generativeai as genai

# 페이지 설정
st.set_page_config(
    page_title="나만의 주제 선정하기",
    page_icon="✨",
    layout="wide"
)

# CSS 스타일
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Noto Sans KR', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #faf5ff 0%, #f3e8ff 50%, #ede9fe 100%);
    }
    
    header, footer, #MainMenu {visibility: hidden;}
    
    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
    
    /* 버튼 스타일 */
    .stButton > button {
        background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 32px;
        font-weight: 600;
        font-size: 16px;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.5);
    }
    
    /* 텍스트 입력 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border: 2px solid #e9d5ff;
        border-radius: 10px;
        font-size: 15px;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #8b5cf6;
        box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2);
    }
    
    /* selectbox */
    .stSelectbox > div > div {
        border-radius: 8px;
    }
    
    /* expander */
    .streamlit-expanderHeader {
        background: #f5f3ff;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# 세션 상태 초기화
if 'step' not in st.session_state:
    st.session_state.step = 0
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'niche_ideas' not in st.session_state:
    st.session_state.niche_ideas = []
if 'demand_analysis' not in st.session_state:
    st.session_state.demand_analysis = {}
if 'profit_analysis' not in st.session_state:
    st.session_state.profit_analysis = {}
if 'competition_analysis' not in st.session_state:
    st.session_state.competition_analysis = {}
if 'scores' not in st.session_state:
    st.session_state.scores = {}
if 'final_strategy' not in st.session_state:
    st.session_state.final_strategy = ""

# 질문 목록
QUESTIONS = [
    "즐겁게 시간을 보내는 활동은 무엇인가요? (게임, 운동, 요리 등)",
    "친구들이 나에게 자주 조언을 구하는 분야는 무엇인가요?",
    "구글 검색 없이 1시간 동안 이야기할 수 있는 주제는 무엇인가요?",
    "지난 1년간 내가 돈을 쓴 분야는 무엇인가요? (취미, 책, 강의 등)",
    "남들보다 내가 조금 더 잘 아는 분야는 무엇인가요?",
    "직업이나 경험에서 얻은 전문 지식은 무엇인가요?",
    "3년 후에도 여전히 관심 있을 것 같은 주제는 무엇인가요?",
    "유튜브에서 주로 어떤 콘텐츠를 시청하나요?",
    "SNS에서 주로 어떤 유형의 계정을 팔로우하나요?",
    "만약 돈 걱정 없이 1년을 보낸다면 무엇을 하고 싶나요?"
]

# 진행 단계 표시 함수
def show_progress(current):
    steps = ["아이디어", "수요 검증", "수익성", "경쟁 분석", "최종 선정"]
    
    cols = st.columns(5)
    for i, (col, label) in enumerate(zip(cols, steps)):
        step_num = i + 1
        with col:
            if step_num < current:
                # 완료됨
                st.markdown(f"""
                <div style="text-align:center;padding:8px;">
                    <div style="width:44px;height:44px;background:#10b981;border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;">
                        <span style="color:white;font-weight:bold;font-size:16px;">{step_num}</span>
                    </div>
                    <span style="font-size:13px;color:#6b7280;display:block;line-height:1.3;">{label}</span>
                </div>
                """, unsafe_allow_html=True)
            elif step_num == current:
                # 현재
                st.markdown(f"""
                <div style="text-align:center;padding:8px;">
                    <div style="width:44px;height:44px;background:linear-gradient(135deg,#8b5cf6,#7c3aed);border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 15px rgba(139,92,246,0.4);">
                        <span style="color:white;font-weight:bold;font-size:16px;">{step_num}</span>
                    </div>
                    <span style="font-size:13px;color:#7c3aed;font-weight:600;display:block;line-height:1.3;">{label}</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                # 아직
                st.markdown(f"""
                <div style="text-align:center;padding:8px;">
                    <div style="width:44px;height:44px;background:#e5e7eb;border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;">
                        <span style="color:#9ca3af;font-weight:bold;font-size:16px;">{step_num}</span>
                    </div>
                    <span style="font-size:13px;color:#9ca3af;display:block;line-height:1.3;">{label}</span>
                </div>
                """, unsafe_allow_html=True)
    
    # 진행 바
    progress = (current - 1) / 4 if current > 1 else 0
    st.progress(progress)
    st.markdown("<br>", unsafe_allow_html=True)

# Gemini API 호출 함수
def call_gemini(prompt, api_key):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"API 오류: {str(e)}")
        return None

# 니치 아이디어 생성 함수
def generate_niche_ideas(answers, api_key):
    answers_text = "\n".join([f"Q{i+1}. {q}: {a}" for i, (q, a) in enumerate(zip(QUESTIONS, answers.values())) if a])
    
    prompt = f"""
당신은 유튜브 채널 니치(주제) 전문 컨설턴트입니다.
아래 사용자의 답변을 분석하여 유튜브 채널에 적합한 니치 아이디어 5개를 추천해주세요.

[사용자 답변]
{answers_text}

[요구사항]
1. 사용자의 관심사, 전문성, 열정을 고려하여 맞춤형 니치를 추천하세요.
2. 각 니치는 구체적이고 타겟이 명확해야 합니다 (예: "요리" X, "1인가구 자취생을 위한 10분 간편식" O)
3. 수익화 가능성이 있는 니치를 추천하세요.

[출력 형식 - 반드시 JSON만]
[
    {{"title": "니치 제목1", "description": "니치에 대한 상세 설명 (2-3문장)"}},
    {{"title": "니치 제목2", "description": "니치에 대한 상세 설명 (2-3문장)"}},
    {{"title": "니치 제목3", "description": "니치에 대한 상세 설명 (2-3문장)"}},
    {{"title": "니치 제목4", "description": "니치에 대한 상세 설명 (2-3문장)"}},
    {{"title": "니치 제목5", "description": "니치에 대한 상세 설명 (2-3문장)"}}
]
"""
    
    response = call_gemini(prompt, api_key)
    if response:
        try:
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except:
            pass
    return None

# 수요 분석 함수
def analyze_demand(niche_ideas, api_key):
    niches_text = "\n".join([f"니치{i+1}: {n['title']}" for i, n in enumerate(niche_ideas)])
    
    prompt = f"""
유튜브 니치 수요 분석가입니다. 각 니치별로 다르게 분석해주세요.

[니치 목록]
{niches_text}

[JSON 형식으로만 출력 - 반드시 니치1, 니치2, 니치3, 니치4, 니치5 키 사용]
{{
    "니치1": {{
        "search_volume": "검색량 분석 (구체적 수치나 수준)",
        "trend": "트렌드 분석 (상승/유지/하락 및 이유)", 
        "audience": "타겟 오디언스 (연령, 성별, 특성)",
        "community": "관련 커뮤니티 활성도",
        "overall": "종합 수요 평가 (한 문장)"
    }},
    "니치2": {{ ... }},
    "니치3": {{ ... }},
    "니치4": {{ ... }},
    "니치5": {{ ... }}
}}
"""
    
    response = call_gemini(prompt, api_key)
    if response:
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except:
            pass
    return {}

# 수익성 분석 함수
def analyze_profit(niche_ideas, api_key):
    niches_text = "\n".join([f"니치{i+1}: {n['title']}" for i, n in enumerate(niche_ideas)])
    
    prompt = f"""
유튜브 수익화 전문가입니다. 각 니치별로 다르게 분석해주세요.

[니치 목록]
{niches_text}

[JSON 형식으로만 출력 - 반드시 니치1, 니치2, 니치3, 니치4, 니치5 키 사용]
{{
    "니치1": {{
        "cpm": "예상 CPM (구체적 금액 범위)",
        "affiliate": "제휴 마케팅 (어떤 제품/서비스)",
        "sponsorship": "협찬 가능성 (어떤 브랜드)",
        "digital_product": "디지털 상품 (어떤 상품 가능)",
        "overall": "종합 수익성 평가 (한 문장)"
    }},
    "니치2": {{ ... }},
    "니치3": {{ ... }},
    "니치4": {{ ... }},
    "니치5": {{ ... }}
}}
"""
    
    response = call_gemini(prompt, api_key)
    if response:
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except:
            pass
    return {}

# 경쟁 분석 함수
def analyze_competition(niche_ideas, api_key):
    niches_text = "\n".join([f"니치{i+1}: {n['title']}" for i, n in enumerate(niche_ideas)])
    
    prompt = f"""
유튜브 경쟁 분석가입니다. 각 니치별로 다르게 분석해주세요.

[니치 목록]
{niches_text}

[JSON 형식으로만 출력 - 반드시 니치1, 니치2, 니치3, 니치4, 니치5 키 사용]
{{
    "니치1": {{
        "channel_count": "예상 채널 수 (많음/보통/적음)",
        "top_channels": "상위 채널 규모 (구독자 수준)",
        "entry_barrier": "진입 장벽 (높음/보통/낮음 및 이유)",
        "differentiation": "차별화 방법 (구체적 제안)",
        "overall": "종합 경쟁 평가 (한 문장)"
    }},
    "니치2": {{ ... }},
    "니치3": {{ ... }},
    "니치4": {{ ... }},
    "니치5": {{ ... }}
}}
"""
    
    response = call_gemini(prompt, api_key)
    if response:
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except:
            pass
    return {}

# 최종 전략 생성 함수
def generate_final_strategy(best_niche, api_key):
    prompt = f"""
유튜브 성장 전문가입니다. 아래 니치에 대한 시작 전략을 작성해주세요.

[선정된 니치]
{best_niche}

마크다운 형식으로 작성:

## 🎬 추천 영상 제목 5가지
(클릭을 유도하는 매력적인 제목)

## 💰 수익화 방법 3가지
(구체적인 실행 방안)

## ✨ 차별화 전략
(경쟁자와 다르게 할 방법)

## 📅 첫 달 실행 계획
(주차별 할 일)

## 🎯 성공 팁 3가지

한국어로 상세하게 작성해주세요.
"""
    
    return call_gemini(prompt, api_key)

# ========== 화면 렌더링 ==========

# 0단계: 시작 화면
if st.session_state.step == 0:
    # 중앙 정렬 레이아웃
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style="text-align:center;padding:40px 0;">
            <div style="width:80px;height:80px;background:linear-gradient(135deg,#8b5cf6,#7c3aed);border-radius:20px;margin:0 auto 24px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 40px rgba(139,92,246,0.3);">
                <span style="font-size:40px;">✨</span>
            </div>
            <h1 style="color:#5b21b6;font-size:32px;margin-bottom:12px;">나만의 주제 선정하기</h1>
            <p style="color:#6b7280;font-size:16px;line-height:1.6;">
                AI가 도와주는 5단계 프로세스를 통해<br>
                지속 가능하고 수익성 있는 콘텐츠 주제를 찾아보세요.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # API 안내 박스
        st.markdown("""
        <div style="background:white;border-radius:16px;padding:24px;margin:20px 0;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
            <h3 style="color:#5b21b6;margin-bottom:16px;">🔑 Gemini API 키 발급 방법</h3>
            <div style="color:#4b5563;font-size:14px;line-height:1.8;">
                <p><b>1.</b> 아래 링크 클릭 → Google AI Studio 접속</p>
                <p><b>2.</b> Google 계정으로 로그인</p>
                <p><b>3.</b> <b>Get API key</b> → <b>Create API key</b> 클릭</p>
                <p><b>4.</b> 생성된 키를 복사해서 아래에 붙여넣기</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("🔗 [**Google AI Studio 바로가기**](https://aistudio.google.com/app/apikey)")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        api_key = st.text_input(
            "API 키",
            type="password",
            placeholder="AIzaSy... 형식의 키를 붙여넣으세요",
            label_visibility="collapsed"
        )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("✨ 프로세스 시작하기", use_container_width=True):
            if api_key and api_key.startswith("AIza"):
                st.session_state.api_key = api_key
                st.session_state.step = 1
                st.rerun()
            else:
                st.error("올바른 API 키를 입력해주세요!")

# 1단계: 아이디어 (질문)
elif st.session_state.step == 1:
    show_progress(1)
    
    # 헤더
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:24px;margin-bottom:24px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
        <div style="text-align:center;">
            <span style="font-size:32px;">📝</span>
            <h2 style="color:#5b21b6;margin:12px 0 8px;">1단계: 관심사와 전문성 브레인스토밍</h2>
            <p style="color:#6b7280;">최소 10분 이상 고민해 보세요. 이 답변들이 여러분의 니치를 찾는 기초가 됩니다.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("questions_form"):
        answers = {}
        
        col1, col2 = st.columns(2)
        
        for i, question in enumerate(QUESTIONS):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style="background:white;border-radius:12px;padding:16px;margin-bottom:12px;border:1px solid #e9d5ff;">
                    <p style="color:#5b21b6;font-weight:600;margin-bottom:8px;font-size:14px;">{i+1}. {question}</p>
                </div>
                """, unsafe_allow_html=True)
                answers[f"q{i+1}"] = st.text_area(
                    f"q{i+1}",
                    key=f"q{i+1}",
                    height=80,
                    placeholder="여기에 입력하세요...",
                    label_visibility="collapsed"
                )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        submitted = st.form_submit_button("🤖 AI로 니치 아이디어 생성하기", use_container_width=True)
        
        if submitted:
            filled = [a for a in answers.values() if a.strip()]
            if len(filled) < 3:
                st.error("최소 3개 이상의 질문에 답변해주세요!")
            else:
                st.session_state.answers = answers
                st.session_state.step = 99
                st.rerun()

# 로딩 상태
elif st.session_state.step == 99:
    show_progress(1)
    
    st.markdown("""
    <div style="text-align:center;padding:80px 0;">
        <div style="font-size:48px;margin-bottom:24px;">🔍</div>
        <h2 style="color:#5b21b6;">답변을 분석하여 최적의 니치 아이디어를 생성하고 있습니다...</h2>
        <p style="color:#6b7280;">AI가 데이터를 처리하는 동안 잠시만 기다려주세요. 약 10~20초 정도 소요될 수 있습니다.</p>
    </div>
    """, unsafe_allow_html=True)
    
    niche_ideas = generate_niche_ideas(st.session_state.answers, st.session_state.api_key)
    
    if niche_ideas:
        st.session_state.niche_ideas = niche_ideas
        st.session_state.step = 2
        st.rerun()
    else:
        st.error("니치 아이디어 생성에 실패했습니다. API 키를 확인해주세요.")
        if st.button("← 다시 시도"):
            st.session_state.step = 1
            st.rerun()

# 2단계: 수요 검증
elif st.session_state.step == 2:
    show_progress(2)
    
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:24px;margin-bottom:24px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
        <div style="text-align:center;">
            <span style="font-size:32px;">📊</span>
            <h2 style="color:#5b21b6;margin:12px 0 8px;">2단계: 수요 검증</h2>
            <p style="color:#6b7280;">사람들이 이 주제를 찾고 있나요?</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 체크리스트
    st.markdown("""
    <div style="background:#fef3c7;border-radius:12px;padding:16px 20px;margin-bottom:24px;border-left:4px solid #f59e0b;">
        <p style="color:#92400e;font-weight:600;margin-bottom:8px;">✅ 이 단계 체크리스트:</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 유튜브 검색어 자동완성이 5개 이상인가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 구글 트렌드 검색량이 유지되거나 상승 중인가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 관련 영상 평균 조회수가 1만 이상인가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 활발한 커뮤니티나 카페가 있나요?</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.demand_analysis:
        with st.spinner("🔍 AI가 각 니치별 수요를 분석 중입니다..."):
            st.session_state.demand_analysis = analyze_demand(st.session_state.niche_ideas, st.session_state.api_key)
    
    for i, niche in enumerate(st.session_state.niche_ideas):
        st.markdown(f"""
        <div style="background:white;border-radius:12px;padding:20px;margin-bottom:16px;border-left:4px solid #8b5cf6;box-shadow:0 2px 10px rgba(0,0,0,0.03);">
            <h3 style="color:#5b21b6;margin-bottom:8px;">{niche['title']}</h3>
            <p style="color:#6b7280;font-size:14px;">{niche['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("📈 수요 분석 보기"):
            analysis = st.session_state.demand_analysis.get(f"니치{i+1}", {})
            if analysis:
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**🔍 검색량:** {analysis.get('search_volume', 'N/A')}")
                    st.markdown(f"**📈 트렌드:** {analysis.get('trend', 'N/A')}")
                with col2:
                    st.markdown(f"**👥 타겟:** {analysis.get('audience', 'N/A')}")
                    st.markdown(f"**💬 커뮤니티:** {analysis.get('community', 'N/A')}")
                st.info(f"**📋 종합:** {analysis.get('overall', 'N/A')}")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← 이전", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with col2:
        if st.button("다음 단계 →", use_container_width=True):
            st.session_state.step = 3
            st.rerun()

# 3단계: 수익성 분석
elif st.session_state.step == 3:
    show_progress(3)
    
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:24px;margin-bottom:24px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
        <div style="text-align:center;">
            <span style="font-size:32px;">💰</span>
            <h2 style="color:#5b21b6;margin:12px 0 8px;">3단계: 수익성 분석</h2>
            <p style="color:#6b7280;">이 니치로 수익을 창출할 수 있나요?</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background:#fef3c7;border-radius:12px;padding:16px 20px;margin-bottom:24px;border-left:4px solid #f59e0b;">
        <p style="color:#92400e;font-weight:600;margin-bottom:8px;">✅ 이 단계 체크리스트:</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 예상 CPM이 높은 카테고리인가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 제휴 마케팅이나 협찬 가능한 제품이 있나요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 전자책이나 강의 등 디지털 상품 판매가 가능한가요?</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.profit_analysis:
        with st.spinner("🔍 AI가 각 니치별 수익성을 분석 중입니다..."):
            st.session_state.profit_analysis = analyze_profit(st.session_state.niche_ideas, st.session_state.api_key)
    
    for i, niche in enumerate(st.session_state.niche_ideas):
        st.markdown(f"""
        <div style="background:white;border-radius:12px;padding:20px;margin-bottom:16px;border-left:4px solid #8b5cf6;box-shadow:0 2px 10px rgba(0,0,0,0.03);">
            <h3 style="color:#5b21b6;margin-bottom:8px;">{niche['title']}</h3>
            <p style="color:#6b7280;font-size:14px;">{niche['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("💵 수익성 분석 보기"):
            analysis = st.session_state.profit_analysis.get(f"니치{i+1}", {})
            if analysis:
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**💵 CPM:** {analysis.get('cpm', 'N/A')}")
                    st.markdown(f"**🔗 제휴:** {analysis.get('affiliate', 'N/A')}")
                with col2:
                    st.markdown(f"**🤝 협찬:** {analysis.get('sponsorship', 'N/A')}")
                    st.markdown(f"**📦 상품:** {analysis.get('digital_product', 'N/A')}")
                st.info(f"**📋 종합:** {analysis.get('overall', 'N/A')}")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← 이전", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with col2:
        if st.button("다음 단계 →", use_container_width=True):
            st.session_state.step = 4
            st.rerun()

# 4단계: 경쟁 분석
elif st.session_state.step == 4:
    show_progress(4)
    
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:24px;margin-bottom:24px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
        <div style="text-align:center;">
            <span style="font-size:32px;">🏆</span>
            <h2 style="color:#5b21b6;margin:12px 0 8px;">4단계: 경쟁 분석</h2>
            <p style="color:#6b7280;">진입 장벽이 너무 높진 않나요?</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background:#fef3c7;border-radius:12px;padding:16px 20px;margin-bottom:24px;border-left:4px solid #f59e0b;">
        <p style="color:#92400e;font-weight:600;margin-bottom:8px;">✅ 이 단계 체크리스트:</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 검색 결과 수가 너무 많지 않은가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 상위 채널 중 구독자 10만 미만이 3개 이상인가요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 최근 성장한 신규 채널이 있나요?</p>
        <p style="color:#78350f;font-size:14px;margin:4px 0;">• 기존 영상보다 더 좋은 콘텐츠로 만들 수 있나요?</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.competition_analysis:
        with st.spinner("🔍 AI가 각 니치별 경쟁 상황을 분석 중입니다..."):
            st.session_state.competition_analysis = analyze_competition(st.session_state.niche_ideas, st.session_state.api_key)
    
    for i, niche in enumerate(st.session_state.niche_ideas):
        st.markdown(f"""
        <div style="background:white;border-radius:12px;padding:20px;margin-bottom:16px;border-left:4px solid #8b5cf6;box-shadow:0 2px 10px rgba(0,0,0,0.03);">
            <h3 style="color:#5b21b6;margin-bottom:8px;">{niche['title']}</h3>
            <p style="color:#6b7280;font-size:14px;">{niche['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("🔍 경쟁 분석 보기"):
            analysis = st.session_state.competition_analysis.get(f"니치{i+1}", {})
            if analysis:
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**📊 채널 수:** {analysis.get('channel_count', 'N/A')}")
                    st.markdown(f"**🏆 상위:** {analysis.get('top_channels', 'N/A')}")
                with col2:
                    st.markdown(f"**🚧 진입:** {analysis.get('entry_barrier', 'N/A')}")
                    st.markdown(f"**✨ 차별화:** {analysis.get('differentiation', 'N/A')}")
                st.info(f"**📋 종합:** {analysis.get('overall', 'N/A')}")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← 이전", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    with col2:
        if st.button("다음 단계 →", use_container_width=True):
            st.session_state.step = 5
            st.rerun()

# 5단계: 최종 선정 매트릭스
elif st.session_state.step == 5:
    show_progress(5)
    
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:24px;margin-bottom:24px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
        <div style="text-align:center;">
            <span style="font-size:32px;">📋</span>
            <h2 style="color:#5b21b6;margin:12px 0 8px;">5단계: 최종 선정 매트릭스</h2>
            <p style="color:#6b7280;">각 니치를 1점에서 5점 사이로 평가하세요. 총점이 가장 높은 니치가 우승입니다.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    scores = {}
    
    for i, niche in enumerate(st.session_state.niche_ideas):
        st.markdown(f"""
        <div style="background:white;border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:0 2px 10px rgba(0,0,0,0.03);">
            <h3 style="color:#5b21b6;margin-bottom:4px;">{i+1}. {niche['title']}</h3>
            <p style="color:#6b7280;font-size:14px;">{niche['description']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            passion = st.selectbox("열정", [1,2,3,4,5], index=2, key=f"p_{i}")
        with col2:
            demand = st.selectbox("수요", [1,2,3,4,5], index=2, key=f"d_{i}")
        with col3:
            profit = st.selectbox("수익성", [1,2,3,4,5], index=2, key=f"pr_{i}")
        with col4:
            competition = st.selectbox("경쟁", [1,2,3,4,5], index=2, key=f"c_{i}")
        with col5:
            sustainability = st.selectbox("지속성", [1,2,3,4,5], index=2, key=f"s_{i}")
        with col6:
            total = passion + demand + profit + competition + sustainability
            st.markdown(f"<div style='background:linear-gradient(135deg,#8b5cf6,#7c3aed);color:white;padding:8px 16px;border-radius:20px;text-align:center;font-weight:600;margin-top:28px;'>{total}점</div>", unsafe_allow_html=True)
        
        scores[niche['title']] = {'total': total, 'niche': niche}
        st.markdown("---")
    
    st.session_state.scores = scores
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← 이전", use_container_width=True):
            st.session_state.step = 4
            st.rerun()
    with col2:
        if st.button("🎉 나의 니치 확인하기", use_container_width=True):
            st.session_state.step = 6
            st.rerun()

# 6단계: 최종 결과
elif st.session_state.step == 6:
    best = max(st.session_state.scores.items(), key=lambda x: x[1]['total'])
    best_title = best[0]
    best_score = best[1]['total']
    best_niche = best[1]['niche']
    
    st.markdown("""
    <div style="text-align:center;padding:40px 0;">
        <h1 style="color:#5b21b6;font-size:36px;">🎉 축하합니다!</h1>
        <p style="color:#6b7280;font-size:16px;">당신에게 최적화된 니치는:</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#8b5cf6,#7c3aed);border-radius:20px;padding:40px;text-align:center;margin-bottom:32px;box-shadow:0 10px 40px rgba(139,92,246,0.3);">
        <h2 style="color:white;font-size:24px;margin-bottom:12px;">{best_title}</h2>
        <p style="color:rgba(255,255,255,0.9);font-size:16px;">총점: {best_score}/25</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.final_strategy:
        with st.spinner("🚀 AI가 맞춤 시작 전략을 생성 중입니다..."):
            strategy = generate_final_strategy(f"{best_title}: {best_niche['description']}", st.session_state.api_key)
            if strategy:
                st.session_state.final_strategy = strategy
    
    if st.session_state.final_strategy:
        st.markdown("""
        <div style="background:white;border-radius:16px;padding:32px;box-shadow:0 4px 20px rgba(0,0,0,0.05);">
            <h2 style="color:#5b21b6;margin-bottom:24px;">✨ AI 퀵 스타트 전략</h2>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(st.session_state.final_strategy)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("🔄 다시 시작하기", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()