
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus


def fetch_news(topic=None, max_results=20):

    """
    Fetch news articles from Google News RSS.
    Supports general news and any keyword search.
    """

    base_url = "https://news.google.com/rss"

    if topic:
        url = (
            f"{base_url}/search?q={quote_plus(topic)}"
            "&hl=en-IN&gl=IN&ceid=IN:en"
        )
    else:
        url = (
            f"{base_url}"
            "?hl=en-IN&gl=IN&ceid=IN:en"
        )

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.content,
            "xml"
        )

        articles = []

        for item in soup.find_all("item")[:max_results]:

            title = item.find("title")
            link = item.find("link")
            pub_date = item.find("pubDate")
            source = item.find("source")
            description = item.find("description")

            article = {
                "title": title.get_text(strip=True) if title else "No title",
                "link": link.get_text(strip=True) if link else "",
                "time": pub_date.get_text(strip=True) if pub_date else "Date unavailable",
                "source": source.get_text(strip=True) if source else "Google News",
                "description": description.get_text(" ", strip=True) if description else "",
                "category": topic if topic else "World"
            }

            articles.append(article)

        return articles

    except requests.exceptions.RequestException as error:
        print("News fetching error:", error)
        return []

    except Exception as error:
        print("Error processing news:", error)
        return []


# Test the news scraper
if __name__ == "__main__":

    print("Starting News Scraper...")

    news = fetch_news(max_results=10)

    print("Total articles fetched:", len(news))

    if news:
        for article in news:
            print("\nHeadline:", article["title"])
            print("Source:", article["source"])
            print("Published:", article["time"])
            print("Link:", article["link"])
    else:
        print("No news articles received. Check your internet connection.")
