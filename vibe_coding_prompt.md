# 🛡️ X Intelligence Dashboard: 전문가용 바이브코딩 프롬프트

본 문서는 X(Twitter) 데이터 수집 및 AI 안보 분석 리포트 자동화 시스템을 다른 LLM(GPT, Claude 등)을 통해 재현하거나 고도화할 때 일관된 성능을 보장하기 위해 작성된 가이드라인입니다.

---

## 🎯 목적
X(Twitter) 전문가 계정들의 포스트를 실시간 모니터링하고, Gemini AI를 통해 핵심 안보 인사이트를 요약하여 PDF 리포트로 생성하는 Streamlit 대시보드를 구축한다.

---

## 🏗️ 핵심 기술 스택 및 인증 전략 (MANDATORY)

### 1. 데이터 수집 (Anti-Bot & Auth Strategy)
- **금지사항**: `twikit` 등 직접 로그인 방식은 계정 차단 및 Challenge 발생 위험이 높으므로 배제한다.
- **권장사항**: **인증이 필요 없는 RSS Bridge** 방식을 채택한다. (`feedparser` 라이브러리 활용)
- **다중 경로**: Nitter 인스턴스(`nitter.net`, `nitter.cz` 등)와 RSSHub(`rsshub.app`)를 다중 브릿지로 설정하여 한곳이 막혀도 우회 가능하도록 `Scraper` 클래스를 설계한다.

### 2. AI 분석 (Gemini Model Configuration)
- **라이브러리**: `google-generativeai` 사용.
- **모델 식별자**: v1beta API 환경에서의 404 오류 방지를 위해 반드시 **`models/gemini-2.0-flash`** 또는 **`gemini-1.5-flash-latest`**를 명시적으로 사용한다.
- **페르소나**: '미 국가 안보 및 한반도 정세 분석 전문가'를 부여하여 전문적이고 객관적인 한국어 요약을 생성한다.

### 3. PDF 생성 및 한글 지원
- **라이브러리**: `fpdf2` 사용.
- **폰트 설정**: `add_font`를 통해 시스템 폰트(Windows: `Malgun Gothic`, Linux: `NanumGothic`)를 반드시 로드한다.
- **예외 처리**: `multi_cell` 렌더링 시 이모지나 특수문자로 인한 오류를 방지하기 위해 `encode('latin-1', 'replace')` 필터링 로직을 포함하고, 최종 출력은 `bytes`로 반환하여 Streamlit `download_button`과 호환시킨다.

---

## 🛠️ 모듈별 구현 가이드

### 📁 `models.py`
- `Post` 모델 정의: `id`, `expert_name`, `username`, `content`, `timestamp`, `is_relevant`, `url`.
- Pydantic 또는 `dataclass`를 활용하여 데이터 구조를 정형화한다.

### 📁 `scraper.py`
- `EXPERTS` 딕셔너리 관리: 사용자 ID를 키로, 표시 이름을 값으로 설정.
- `RELEVANT_KEYWORDS` 필터링: 안보 관련 키워드 포함 여부에 따라 `is_relevant` 플래그 설정.
- `async`와 `asyncio.sleep`을 활용하여 수집 시 요청 속도를 조절한다.

### 📁 `report_generator.py`
- `GeminiAnalyzer`: `generate_content_async` 비동기 메서드를 사용하여 분석 실행.
- `PDFGenerator`: 폰트 로드 실패 시 `Helvetica` 폴백 로직과 자동 줄바꿈(`set_auto_page_break`) 설정.

### 📁 `app.py` (Streamlit UI)
- 사이드바: Gemini API Key 입력(`type="password"`) 및 전문가 목록 표시.
- 메인 섹션: 수집된 포스트 피드(실시간)와 AI 분석 결과(리포트)를 2열 레이아웃으로 배치.
- 상태 관리: `st.session_state`를 사용하여 페이지 새로고침 시에도 데이터가 유지되도록 설계.

---

## 💡 디버깅 & 운용 팁
- **429 Quota Exceeded**: 무료 계정일 경우 요청 횟수 제한 안내 메시지를 출력한다.
- **RSS Bridge Timeout**: 특정 서버가 응답하지 않을 경우 다음 서버로 즉시 전환하는 로직이 필수적이다.
- **Glyph Missing**: PDF 생성 시 특정 글자가 폰트에 없을 경우 경고가 발생할 수 있으나, 인코딩 필터링을 통해 파일 생성이 중단되지 않도록 한다.
