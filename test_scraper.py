from scraper import NewsScraper

def test():
    scraper = NewsScraper()
    query = "안보"
    print(f"Testing search for: {query}")
    
    print("\n[한미일보]")
    results = scraper.search_hanmiilbo(query)
    for r in results[:3]:
        print(f"- {r.title} ({r.url})")
        
    print("\n[파이낸스 투데이]")
    results = scraper.search_fntoday(query)
    for r in results[:3]:
        print(f"- {r.title} ({r.url})")
        
    print("\n[스카이데일리]")
    results = scraper.search_skyedaily(query)
    for r in results[:3]:
        print(f"- {r.title} ({r.url})")

if __name__ == "__main__":
    test()
