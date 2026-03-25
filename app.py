import streamlit as st
import pandas as pd
from scraper import NewsScraper
from report_generator import GeminiAnalyzer, PDFGenerator
from models import Article

# Page Configuration
st.set_page_config(page_title="🛡️ News Intelligence Dashboard", layout="wide", page_icon="📰")

# Custom Styling (Enhanced Aesthetics)
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #1f77b4;
        color: white;
    }
    .article-card {
        padding: 15px;
        border-radius: 10px;
        background: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialization
if 'all_articles' not in st.session_state:
    st.session_state.all_articles = []
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = ""

# Sidebar
st.sidebar.title("🔍 설정")
gemini_api_key = st.sidebar.text_input("Gemini API Key", type="password", help="분석 기능을 위해 필요합니다.")

st.sidebar.subheader("검색 대상 사이트")
targets = {
    "한미일보": st.sidebar.checkbox("한미일보", value=True),
    "파이낸스 투데이": st.sidebar.checkbox("파이낸스 투데이", value=True),
    "스카이데일리": st.sidebar.checkbox("스카이데일리", value=True)
}

# Main UI
st.title("🛡️ 뉴스 인텔리전스 대시보드")
st.caption("한미일보, 파이낸스 투데이, 스카이데일리 통합 검색 및 AI 분석")

search_query = st.text_input("검색어를 입력하세요 (예: 안보, 인공지능, 경제)", placeholder="검색어 입력 후 Enter")

col1, col2 = st.columns([2, 1])

with col1:
    if st.button("기사 검색 및 수집"):
        if not search_query:
            st.warning("검색어를 입력해주세요.")
        else:
            with st.spinner("기사 수집 중..."):
                scraper = NewsScraper()
                articles = []
                if targets["한미일보"]:
                    articles.extend(scraper.search_hanmiilbo(search_query))
                if targets["파이낸스 투데이"]:
                    articles.extend(scraper.search_fntoday(search_query))
                if targets["스카이데일리"]:
                    articles.extend(scraper.search_skyedaily(search_query))
                
                st.session_state.all_articles = articles
                st.session_state.analysis_result = "" # Reset analysis
                
            if not articles:
                st.info("검색 결과가 없습니다.")
            else:
                st.success(f"{len(articles)}개의 기사를 찾았습니다.")

    # Results Table
    if st.session_state.all_articles:
        st.subheader("📋 수집된 기사 목록")
        df = pd.DataFrame([
            {"출처": a.source, "제목": a.title, "URL": a.url}
            for a in st.session_state.all_articles
        ])
        
        # Display as a table with clickable links
        st.dataframe(
            df, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "URL": st.column_config.LinkColumn("기사 링크")
            }
        )
        
        # Display as cards for better UX
        for a in st.session_state.all_articles:
            with st.container():
                st.markdown(f"""
                <div class="article-card">
                    <strong>[{a.source}]</strong> <a href="{a.url}" target="_blank">{a.title}</a>
                </div>
                """, unsafe_allow_html=True)

with col2:
    st.subheader("🤖 AI 안보 인사이트 분석")
    if not gemini_api_key:
        st.info("사이드바에서 Gemini API Key를 입력하면 AI 분석 기능을 사용할 수 있습니다.")
    elif not st.session_state.all_articles:
        st.info("먼저 기사를 검색해주세요.")
    else:
        if st.button("AI 분석 실행"):
            with st.spinner("AI 분석 중 (Gemini 1.5 Flash)..."):
                analyzer = GeminiAnalyzer(gemini_api_key)
                result = analyzer.analyze_articles(st.session_state.all_articles, search_query)
                st.session_state.analysis_result = result
        
        if st.session_state.analysis_result:
            st.markdown("### 분석 결과")
            st.info(st.session_state.analysis_result)
            
            # PDF Generation
            st.subheader("📄 리포트 생성")
            if st.button("PDF 리포트 생성"):
                pdf_gen = PDFGenerator()
                pdf_bytes = pdf_gen.generate(search_query, st.session_state.analysis_result, st.session_state.all_articles)
                
                st.download_button(
                    label="📤 PDF 요약 리포트 다운로드",
                    data=pdf_bytes,
                    file_name=f"News_Insight_{search_query}.pdf",
                    mime="application/pdf"
                )

# Footer
st.divider()
st.caption("Powered by Antigravity AI | Vibe Coding Philosophy Application")
