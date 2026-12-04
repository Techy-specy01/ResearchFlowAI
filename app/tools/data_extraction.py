from bs4 import BeautifulSoup


def extract_visible_text(html: str) -> str:
    """Extract visible text from HTML, stripping scripts and styles."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "iframe", "svg"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    return " ".join(text.split())
