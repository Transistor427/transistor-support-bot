from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

WIKI_BASE = "https://wiki.z-bolt.ru"
MAX_PAGES = 200


def _is_internal(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.netloc in ("wiki.z-bolt.ru", "")


def _extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def crawl_wiki(start_url: str = WIKI_BASE) -> list[dict]:
    visited: set[str] = set()
    queue = [start_url]
    documents: list[dict] = []

    with httpx.Client(timeout=20.0, follow_redirects=True) as client:
        while queue and len(visited) < MAX_PAGES:
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)

            try:
                response = client.get(url)
                response.raise_for_status()
            except httpx.HTTPError:
                continue

            text = _extract_text(response.text)
            if len(text) > 200:
                documents.append(
                    {
                        "text": text,
                        "source": url,
                        "metadata": {"type": "wiki", "url": url},
                    }
                )

            soup = BeautifulSoup(response.text, "html.parser")
            for link in soup.find_all("a", href=True):
                next_url = urljoin(url, link["href"]).split("#")[0]
                if _is_internal(next_url) and next_url not in visited:
                    queue.append(next_url)

    return documents
