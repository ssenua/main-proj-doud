import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def download_page(url, user_agent, timeout=10):
    response = requests.get(url, headers={"User-Agent": user_agent}, timeout=timeout)
    if response.status_code != 200:
        return None
    return response.text


def get_visible_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    return " ".join(soup.get_text(separator=" ").split())


def find_search_term_matches(html, search_term, context_chars=60, max_matches=5):
    term = search_term.strip()
    if not term:
        return []

    text = get_visible_text(html)
    snippets = []
    for match in re.finditer(re.escape(term), text, flags=re.IGNORECASE):
        start = max(0, match.start() - context_chars)
        end = min(len(text), match.end() + context_chars)
        snippets.append(text[start:end].strip())
        if len(snippets) == max_matches:
            break
    return snippets


def extract_internal_links(html, current_url, start_url):
    soup = BeautifulSoup(html, "html.parser")
    domain = urlparse(start_url).netloc

    links = []
    for a in soup.find_all("a", href=True):
        url = urljoin(current_url, a["href"]).split("#")[0]
        if url and urlparse(url).netloc == domain and url not in links:
            links.append(url)
    return links
