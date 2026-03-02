"""
שואב מבזקים מאתר mivzakim.net – HTML או RSS.
"""

import re
from datetime import datetime
from xml.etree import ElementTree as ET
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

import requests
from bs4 import BeautifulSoup

MIVZAKIM_BASE = "https://mivzakim.net"
MIVZAKIM_RSS = "https://rss.mivzakim.net/rss/category/1"
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "he,en;q=0.9",
})


def _clean_url(url: str) -> str:
    """מסיר פרמטרי utm_ מקישור כדי לקבל קישור נקי (ולמנוע שבירה לשורות)."""
    if not url or "?" not in url:
        return url
    try:
        parsed = urlparse(url)
        qs = parse_qs(parsed.query, keep_blank_values=False)
        for k in list(qs.keys()):
            if k.lower().startswith("utm_"):
                del qs[k]
        new_query = urlencode(qs, doseq=True)
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, new_query, parsed.fragment))
    except Exception:
        return url


def _resolve_redirect(link: str, timeout: int = 10) -> str:
    """עוקב אחרי ההפניה של mivzakim ומחזיר את כתובת היעד האמיתית (ynet, מעריב וכו')."""
    if not link or "mivzakim.net" not in link:
        return link
    try:
        headers = {"Referer": "https://mivzakim.net/"}
        r = SESSION.get(link, allow_redirects=True, timeout=timeout, headers=headers)
        r.raise_for_status()
        final = r.url
        if final and "mivzakim.net" not in urlparse(final).netloc:
            return _clean_url(final)
        # אין הפניית HTTP – מחפשים קישור חיצוני בדף (מטאטי refresh או לינק ב־HTML)
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            href = (a["href"] or "").strip()
            if href.startswith("http") and "mivzakim.net" not in urlparse(href).netloc:
                return _clean_url(href)
        meta = soup.find("meta", attrs={"http-equiv": re.compile("refresh", re.I)})
        if meta and meta.get("content"):
            content = meta["content"]
            if "url=" in content.lower():
                redir_url = content.split("url=", 1)[-1].strip().split(";")[0].strip()
                if redir_url.startswith("http"):
                    return _clean_url(redir_url)
    except Exception:
        pass
    return link


def _parse_time_from_pubdate(pubdate_str: str) -> str:
    """מחלץ HH:MM מ-pubDate של RSS (למשל Mon, 02 Mar 2026 16:21:33 +0200)."""
    if not pubdate_str:
        return ""
    try:
        # פורמט נפוץ: "Mon, 02 Mar 2026 16:21:33 +0200"
        parts = pubdate_str.strip().split()
        if len(parts) >= 5 and ":" in parts[4]:
            return parts[4][:5]  # HH:MM
    except Exception:
        pass
    return ""


def _fetch_from_rss(max_items: int) -> list[tuple[str, str, str]]:
    """שואב מבזקים מ-RSS. מחזיר רשימת (שעה, כותרת, קישור)."""
    items: list[tuple[str, str, str]] = []
    try:
        res = SESSION.get(MIVZAKIM_RSS, timeout=15)
        res.raise_for_status()
        res.encoding = "utf-8"
        root = ET.fromstring(res.text)
    except Exception:
        return items
    # RSS 2.0: channel -> item[]; תמיכה ב-namespace (תגית מסוג {uri}item)
    ns = ""
    for elem in root.iter():
        tag = elem.tag if hasattr(elem.tag, "endswith") else ""
        if not tag.endswith("item"):
            continue
        if tag.startswith("{") and "}" in tag:
            ns = tag.split("}", 1)[0] + "}"
        title_el = elem.find(f"{ns}title") if ns else elem.find("title")
        link_el = elem.find(f"{ns}link") if ns else elem.find("link")
        guid_el = elem.find(f"{ns}guid") if ns else elem.find("guid")
        pub_el = elem.find(f"{ns}pubDate") if ns else elem.find("pubDate")
        title = (title_el.text or "").strip() if title_el is not None else ""
        link = (link_el.text or "").strip() if link_el is not None else ""
        if not link and guid_el is not None:
            link = (guid_el.text or "").strip()
        time_str = _parse_time_from_pubdate((pub_el.text or "").strip() if pub_el is not None else "")
        if title and link:
            items.append((time_str or "--:--", title, link))
        if len(items) >= max_items:
            break
    return items


def fetch_raw_flashes(max_items: int = 80) -> str:
    """
    שואב מבזקי חדשות – קודם מ-RSS (מבנה ברור), אם אין – מדף HTML.
    מחזיר טקסט בפורמט: שעה | כותרת | URL (לאחר פתרון הפניה לקישור אמיתי).
    """
    items = _fetch_from_rss(max_items)

    if not items:
        # נפילה ל-HTML אם RSS ריק או נכשל
        today = datetime.now().strftime("%Y-%m-%d")
        url = f"{MIVZAKIM_BASE}/view/category/1/date/{today}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "he,en;q=0.9",
        }
        try:
            res = SESSION.get(url, headers=headers, timeout=15)
            res.raise_for_status()
            res.encoding = "utf-8"
            soup = BeautifulSoup(res.text, "html.parser")
            tables = soup.find_all("table")
            for table in tables:
                for row in table.find_all("tr"):
                    cells = row.find_all("td")
                    if len(cells) >= 4:
                        time_cell = cells[1].get_text(strip=True)
                        title_cell = cells[3]
                        title = title_cell.get_text(strip=True)
                        link = ""
                        a = title_cell.find("a", href=True)
                        if a:
                            href = a["href"].strip()
                            if href.startswith("http"):
                                link = href
                            elif href.startswith("//"):
                                link = "https:" + href
                            elif href.startswith("/"):
                                link = MIVZAKIM_BASE.rstrip("/") + href
                            else:
                                link = MIVZAKIM_BASE.rstrip("/") + "/" + href
                        if title and time_cell and len(time_cell) >= 5:
                            items.append((time_cell, title, link))
                    if len(items) >= max_items:
                        break
                if len(items) >= max_items:
                    break
        except requests.RequestException as e:
            raise ValueError(f"לא ניתן לטעון מבזקים מ-mivzakim.net: {e}")

    # דווקא הקישור עם /rss מפנה ליעד האמיתי (וואלה, י-net וכו'); בלי /rss מקבלים 404
    def _link_to_article(link: str) -> str:
        """לפריטים שלא נפתרים – להציג קישור לדף (בלי /rss)."""
        if link and link.rstrip("/").endswith("/rss"):
            return link.rstrip("/")[:-4]
        return link or ""

    resolved: list[tuple[str, str, str]] = []
    to_resolve = min(20, len(items))
    for i, (t, title, link) in enumerate(items):
        if link and i < to_resolve:
            # פתרון הפניה עם הקישור המלא (כולל /rss) – רק הוא מפנה ליעד האמיתי
            final = _resolve_redirect(link)
            if final and "mivzakim.net" not in urlparse(final).netloc:
                link = final
            else:
                link = _link_to_article(link)
        else:
            link = _link_to_article(link)
        resolved.append((t, title, link))

    lines = []
    for t, title, url in resolved[:max_items]:
        if url:
            url = url.replace("\n", "").replace("\r", "").strip()
            lines.append(f"{t} | {title} | {url}")
        else:
            lines.append(f"{t} | {title}")
    return "\n".join(lines)
