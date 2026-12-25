import re, html, gzip, zlib
def to_text(b):
    if isinstance(b, bytes) and b[:2] == b'\x1f\x8b':
        b = gzip.decompress(b)
    t = b.decode("utf-8", "ignore") if isinstance(b, bytes) else b
    if "\ufffd" in t or not t.isascii():
        try: t = b.decode("cp1252")
        except Exception: pass
    t = re.sub(r"(?s)<!--.*?-->|<(script|style)[^>]*>.*?</\1>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)
