"""Turn the review pages into single Kajabi Custom Code blocks (kajabi/medlemskapet.html, kajabi/takk.html).

Run: python3 build-kajabi.py
- salgsside.html keeps {{M1_EB}} style placeholders; LINKS below fills them (and in the preview via build-preview).
- All CSS is scoped under .ms so it cannot touch Kajabi's own sections.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://haphuongharley-wq.github.io/maren-pusterommet-review/"
OFFER = "https://www.detlillepusterommet.no/offers/{}/checkout"
LINKS = {  # EB = early bird (10 % lower), REG = ordinary price
    "M1_EB": OFFER.format("FYLVeFzS"), "M6_EB": OFFER.format("LoRvotFm"), "M12_EB": OFFER.format("V6sobXRf"),
    "M1_REG": OFFER.format("bj8NZaTS"), "M6_REG": OFFER.format("BFZTzMr5"), "M12_REG": OFFER.format("E2L2Fjzn"),
}


def scope(css):
    """Prefix every selector with .ms; html/body/:root become .ms itself."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        sel = css[i:j].strip()
        depth, k = 1, j + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        if sel.startswith("@media"):
            out.append(f"{sel}{{{scope(body)}}}")
        elif sel.startswith("@"):
            out.append(f"{sel}{{{body}}}")
        else:
            parts = []
            for s in sel.split(","):
                s = s.strip()
                if s in (":root", "html", "body"):
                    parts.append(".ms")
                elif s.startswith(".eb-over"):
                    parts.append(s.replace(".eb-over", ".eb-over .ms", 1))
                elif s.startswith(".reg"):
                    parts.append(".ms " + s)
                else:
                    parts.append(".ms " + s)
            out.append(f"{','.join(parts)}{{{body}}}")
        i = k
    return "\n".join(out)


def build(src, out):
    s = (HERE / src).read_text()
    css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
    body = re.search(r"<body[^>]*>(.*)</body>", s, re.S).group(1)
    body = re.sub(r"<nav style=.*?</nav>\s*", "", body, flags=re.S)
    body = re.sub(r"<footer>.*?</footer>", "", body, flags=re.S)
    body = body.replace('src="img/', f'src="{BASE}img/')
    for k, v in LINKS.items():
        body = body.replace("{{" + k + "}}", v)
    assert "{{" not in body, "unfilled link"
    fonts = "\n".join(re.findall(r"<link [^>]*(?:gstatic|googleapis)[^>]*>", s))
    (HERE / "kajabi").mkdir(exist_ok=True)
    code = f'{fonts}\n<style>\n{scope(css)}\n.ms{{overflow-x:clip}}\n[data-nova-role="powered-by"]{{display:none!important}}\n</style>\n<div class="ms">\n{body.strip()}\n</div>\n'
    (HERE / "kajabi" / out).write_text(code)
    print(out, len(code), "chars")


if __name__ == "__main__":
    build("salgsside.html", "medlemskapet.html")
    build("takk.html", "takk.html")
