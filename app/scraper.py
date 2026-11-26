import httpx
from bs4 import BeautifulSoup
from fastapi import HTTPException


async def fetch_and_extract_website(url: str) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail=f"Request timed out while connecting to {url}")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Website returned HTTP {exc.response.status_code} and could not be accessed."
        )
    except httpx.RequestError as exc:
        raise HTTPException(status_code=400, detail=f"Unable to reach website: {str(exc)}")

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content tags
    for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else "No Title Found"

    def get_meta(attr_name: str, attr_val: str) -> str:
        tag = soup.find("meta", attrs={attr_name: attr_val})
        return tag["content"].strip() if tag and tag.get("content") else ""

    meta_desc = get_meta("name", "description") or get_meta("property", "og:description") or "No Meta Description"
    meta_keywords = get_meta("name", "keywords") or "None"
    og_site_name = get_meta("property", "og:site_name") or "Unknown"

    headings = [
        f"{h.name.upper()}: {h.get_text(' ', strip=True)}"
        for h in soup.find_all(["h1", "h2", "h3"])
        if h.get_text(strip=True)
    ]

    # Extract clean navigation / internal link labels to help identify services
    nav_links = list(dict.fromkeys([
        a.get_text(" ", strip=True)
        for a in soup.find_all("a")
        if 2 < len(a.get_text(strip=True)) < 45
    ]))[:30]

    body_text = " ".join(soup.get_text(separator=" ").split())
    if len(body_text) < 40:
        raise HTTPException(
            status_code=422,
            detail="Website returned insufficient readable text (may require JavaScript rendering or blocks scrapers)."
        )

    return (
        f"Website URL: {url}\n"
        f"Site Name (OG): {og_site_name}\n"
        f"Current Page Title: {title}\n"
        f"Current Meta Description: {meta_desc}\n"
        f"Current Meta Keywords: {meta_keywords}\n"
        f"Navigation & Key Link Labels: {', '.join(nav_links)}\n"
        f"Page Headings:\n" + "\n".join(headings[:25]) + "\n\n"
        f"Website Body Content:\n{body_text[:5000]}"
    )
