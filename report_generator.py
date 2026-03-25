import os
import google.generativeai as genai
from fpdf import FPDF
from typing import List
from models import Article

class GeminiAnalyzer:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        # Using the recommended model from vibe_coding_prompt.md
        self.model = genai.GenerativeModel('gemini-1.5-flash-latest')

    def analyze_articles(self, articles: List[Article], query: str) -> str:
        if not articles:
            return "분석할 기사가 없습니다."
        
        context = "\n".join([f"Source: {a.source}\nTitle: {a.title}\nURL: {a.url}" for a in articles])
        prompt = f"""
너는 '미 국가 안보 및 한반도 정세 분석 전문가'이다. 
다음은 '{query}'에 대한 최신 뉴스 기사 목록이다. 
이 기사들을 바탕으로 현재 상황을 분석하고 핵심 인사이트를 요약하라. 
답변은 반드시 한국어로 작성하며, 전문적이고 객관적인 톤을 유지하라.

기사 목록:
{context}
"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"AI 분석 중 오류 발생: {e}"

class PDFGenerator:
    def __init__(self):
        self.pdf = FPDF()
        self.pdf.set_auto_page_break(auto=True, margin=15)
        
        # Load Korean Font (Windows default: Malgun Gothic)
        font_path = r"C:\Windows\Fonts\malgun.ttf"
        if os.path.exists(font_path):
            self.pdf.add_font("Malgun", "", font_path)
            self.font_name = "Malgun"
        else:
            # Fallback if font not found
            self.pdf.add_font("DejaVu", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") # Linux fallback example
            self.font_name = "Helvetica" # Default fallback

    def generate(self, query: str, analysis: str, articles: List[Article]) -> bytes:
        self.pdf.add_page()
        self.pdf.set_font(self.font_name, size=16)
        self.pdf.cell(200, 10, txt=f"뉴스 분석 리포트: {query}", ln=True, align='C')
        
        self.pdf.ln(10)
        self.pdf.set_font(self.font_name, size=12)
        self.pdf.multi_cell(0, 10, txt="[AI 분석 결과]")
        self.pdf.set_font(self.font_name, size=10)
        
        # Filter special characters as per vibe_coding_prompt.md
        safe_analysis = analysis.encode('utf-8', 'ignore').decode('utf-8')
        self.pdf.multi_cell(0, 7, txt=safe_analysis)
        
        self.pdf.ln(10)
        self.pdf.set_font(self.font_name, size=12)
        self.pdf.multi_cell(0, 10, txt="[참고 기사 목록]")
        self.pdf.set_font(self.font_name, size=9)
        
        for idx, article in enumerate(articles, 1):
            text = f"{idx}. [{article.source}] {article.title}\n   Link: {article.url}"
            safe_text = text.encode('utf-8', 'ignore').decode('utf-8')
            self.pdf.multi_cell(0, 6, txt=safe_text)
            self.pdf.ln(2)
            
        return self.pdf.output(dest='S')
