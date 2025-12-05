from urllib.parse import parse_qs, urlencode, urlparse


def get_current_page_from_url(url: str) -> int:
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    if "page" in qs:
        current_page = qs["page"][-1]
        return int(current_page)
    else:
        return 1


def get_next_page_url(url: str) -> str:
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    if "page" in qs:
        current_page = qs["page"][-1]
        next_page = int(current_page) + 1
    else:
        # assume that current_page = 1
        next_page = 2

    qs["page"] = [next_page]
    query = urlencode(qs, doseq=True)
    return url.split("?")[0] + "?" + query
