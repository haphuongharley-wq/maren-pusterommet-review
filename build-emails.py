"""Render the soft launch emails (Markdown in the private maren-project repo) into e-poster.html.

Run: python3 build-emails.py   (needs the `markdown` package)
Reads ~/maren-project/copy/14-membership-campaign/06-soft-launch-emails-no.md
"""
import html
import re
from pathlib import Path

import markdown

SRC = Path.home() / "maren-project/copy/14-membership-campaign/06-soft-launch-emails-no.md"
OUT = Path(__file__).resolve().parent / "e-poster.html"
SALES = "salgsside.html#priser"

text = SRC.read_text()
parts = re.split(r"\n---\n", text)
intro, emails = parts[0], parts[1:]


def field(block, name):
    m = re.search(rf"\*\*{name}:\*\* (.+)", block)
    return m.group(1).strip() if m else ""


cards, nav = [], []
for i, block in enumerate(emails, 1):
    title = re.search(r"^## (.+)$", block, re.M).group(1)
    subject, pre = field(block, "Emne"), field(block, "Forhåndstekst")
    body = block.split(f"**Forhåndstekst:** {pre}", 1)[1].strip()
    body = body.replace("{{ first_name }}", "Kari")
    body_html = markdown.markdown(body)
    body_html = re.sub(
        r"<p>\[(.+?)\]</p>",
        lambda m: f'<p class="cta"><a class="btn" href="{SALES}" target="_blank" rel="noopener">{m.group(1)}</a></p>',
        body_html,
    )
    nav.append(f'<a href="#e{i}">E{i}<small>{html.escape(title.split(" · ")[1])}</small></a>')
    cards.append(
        f'''<article class="mail" id="e{i}">
  <p class="when">{html.escape(title)}</p>
  <div class="head"><div><span>Emne</span><b>{html.escape(subject)}</b></div><div><span>Forhåndstekst</span><i>{html.escape(pre)}</i></div><div><span>Fra</span>Maren</div></div>
  <div class="body">{body_html}</div>
</article>'''
    )

intro_html = markdown.markdown(re.sub(r"^# .+\n", "", intro).strip().replace("\n", "  \n"))

page = f"""<!DOCTYPE html>
<html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Medlemskapet · e-postene (utkast)</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="review.css"></head>
<body>
<nav class="topnav"><a href="./">← Oversikt</a><a href="salgsside.html">Salgssiden</a><a class="on" href="e-poster.html" aria-current="page">E-postene</a></nav>
<header class="hd"><p class="eyebrow">Medlemskapet · early bird</p><h1>E-postene</h1>{intro_html}</header>
<nav class="mnav" aria-label="E-poster">{''.join(nav)}</nav>
<main class="mails">{''.join(cards)}</main>
<footer>Det lille pusterommet · Utkast til gjennomlesning. «Kari» står i stedet for fornavnet.</footer>
</body></html>
"""
OUT.write_text(page)
print("ok", len(cards), "emails")
