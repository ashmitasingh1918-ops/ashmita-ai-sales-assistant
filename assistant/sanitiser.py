import re

# Matches Markdown links: [label](url)
_MD_LINK = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
# Matches bare http/https URLs (not inside a Markdown link or HTML tag already handled)
_BARE_URL = re.compile(r'https?://\S+')
# Matches HTML <a href="...">...</a>
_HTML_A = re.compile(r'<a\s[^>]*href=["\']([^"\']*)["\'][^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
# Matches HTML <img ...>
_HTML_IMG = re.compile(r'<img\s[^>]*/?>',  re.IGNORECASE)
# Extracts src from an img tag
_IMG_SRC = re.compile(r'src=["\']([^"\']*)["\']', re.IGNORECASE)


def _is_ibm(url: str) -> bool:
    return 'ibm.com' in url


def sanitise_reply(text: str) -> str:
    """Remove every link and image that does not point to ibm.com.

    Applied to every string that leaves the agent before the visitor
    sees it; does not ask the LLM to self-censor.
    """
    # 1. HTML <a> tags — keep inner text, drop tag if not ibm.com
    def _replace_a(m: re.Match) -> str:
        href, inner = m.group(1), m.group(2)
        if _is_ibm(href):
            return m.group(0)
        return inner

    text = _HTML_A.sub(_replace_a, text)

    # 2. HTML <img> tags — drop entirely if not ibm.com
    def _replace_img(m: re.Match) -> str:
        src_m = _IMG_SRC.search(m.group(0))
        if src_m and _is_ibm(src_m.group(1)):
            return m.group(0)
        return ''

    text = _HTML_IMG.sub(_replace_img, text)

    # 3. Markdown links — keep label, drop url if not ibm.com
    def _replace_md(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        if _is_ibm(url):
            return m.group(0)
        return label

    text = _MD_LINK.sub(_replace_md, text)

    # 4. Bare URLs — remove if not ibm.com
    def _replace_bare(m: re.Match) -> str:
        if _is_ibm(m.group(0)):
            return m.group(0)
        return ''

    text = _BARE_URL.sub(_replace_bare, text)

    return text
