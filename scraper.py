import requests
from bs4 import BeautifulSoup
from typing import List
from models import Article
from urllib.parse import urljoin

class NewsScraper:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def search_hanmiilbo(self, query: str) -> List[Article]:
        base_url = "https://www.hanmiilbo.kr"
        search_url = f"{base_url}/news/search.php?s_word={query}"
        articles = []
        try:
            response = requests.get(search_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            # Hanmiilbo is typically UTF-8 but requests might default to ISO-8859-1
            html = response.content.decode('utf-8', 'replace')
            soup = BeautifulSoup(html, "html.parser")
            
            links = soup.select('a[href*="/news/view.php?idx="]:not(.image)')
            seen_urls = set()
            for link in links:
                title = link.get_text(strip=True)
                url = urljoin(base_url, link.get('href'))
                if url not in seen_urls and title:
                    articles.append(Article(title=title, url=url, source="한미일보"))
                    seen_urls.add(url)
        except Exception as e:
            print(f"Error scraping 한미일보: {e}")
        return articles

    def search_fntoday(self, query: str) -> List[Article]:
        base_url = "https://www.fntoday.co.kr"
        search_url = f"{base_url}/news/articleList.html?sc_word={query}"
        articles = []
        try:
            response = requests.get(search_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            html = response.content.decode('utf-8', 'replace')
            soup = BeautifulSoup(html, "html.parser")
            
            links = soup.select('a[href*="articleView.html?idxno="]')
            seen_urls = set()
            for link in links:
                title = link.get_text(strip=True)
                if not title:
                    strong = link.find('strong')
                    if strong:
                        title = strong.get_text(strip=True)
                
                url = urljoin(base_url, link.get('href'))
                if url not in seen_urls and title:
                    articles.append(Article(title=title, url=url, source="파이낸스 투데이"))
                    seen_urls.add(url)
        except Exception as e:
            print(f"Error scraping 파이낸스 투데이: {e}")
        return articles

    def search_skyedaily(self, query: str) -> List[Article]:
        base_url = "https://www.skyedaily.com"
        search_url = f"{base_url}/news/articlelist.html?mode=search&search={query}"
        articles = []
        try:
            response = requests.get(search_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            # Skyedaily uses euc-kr
            try:
                html = response.content.decode('euc-kr')
            except:
                html = response.content.decode('cp949', 'replace')
            
            soup = BeautifulSoup(html, "html.parser")
            
            links = soup.select('a[href*="news_view.html?ID="]')
            seen_urls = set()
            for link in links:
                title = link.get_text(strip=True)
                url = urljoin(base_url, link.get('href'))
                if url not in seen_urls and title:
                    articles.append(Article(title=title, url=url, source="스카이데일리"))
                    seen_urls.add(url)
        except Exception as e:
            print(f"Error scraping 스카이데일리: {e}")
        return articles

    def search_all(self, query: str) -> List[Article]:
        all_articles = []
        all_articles.extend(self.search_hanmiilbo(query))
        all_articles.extend(self.search_fntoday(query))
        all_articles.extend(self.search_skyedaily(query))
        return all_articles
