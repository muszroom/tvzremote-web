#!/usr/bin/env python3
"""Generate static tvz remote pages for every language."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N = Path(__file__).resolve().parent / "i18n"
ORIGIN = "https://tvzremote.app"

LANGS = [
    # code, html lang, og locale, native name, dir, font pack
    ("en", "en", "en_US", "english", "ltr", None),
    ("pl", "pl", "pl_PL", "polski", "ltr", None),
    ("de", "de", "de_DE", "deutsch", "ltr", None),
    ("fr", "fr", "fr_FR", "français", "ltr", None),
    ("es", "es", "es_ES", "español", "ltr", None),
    ("it", "it", "it_IT", "italiano", "ltr", None),
    ("pt", "pt", "pt_PT", "português", "ltr", None),
    ("nl", "nl", "nl_NL", "nederlands", "ltr", None),
    ("sv", "sv", "sv_SE", "svenska", "ltr", None),
    ("tr", "tr", "tr_TR", "türkçe", "ltr", None),
    ("ru", "ru", "ru_RU", "русский", "ltr", "cyrillic"),
    ("uk", "uk", "uk_UA", "українська", "ltr", "cyrillic"),
    ("ar", "ar", "ar_SA", "العربية", "rtl", "arabic"),
    ("hi", "hi", "hi_IN", "हिन्दी", "ltr", "devanagari"),
    ("id", "id", "id_ID", "indonesia", "ltr", None),
    ("ms", "ms", "ms_MY", "melayu", "ltr", None),
    ("th", "th", "th_TH", "ไทย", "ltr", "thai"),
    ("vi", "vi", "vi_VN", "tiếng việt", "ltr", "viet"),
    ("tl", "tl", "tl_PH", "filipino", "ltr", None),
]

PAGES = ("home", "support", "privacy", "terms")
LATIN_EXT = {"pl", "tr", "vi", "tl", "fr", "nl"}  # preload extra latin if useful
# pl/tr definitely need latin-ext; vi needs đ from latin-ext


def load_strings(code: str) -> dict:
    path = I18N / f"{code}.json"
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    missing = [k for k in load_strings.en_keys if k not in data]
    extra = [k for k in data if k not in load_strings.en_keys]
    if missing or extra:
        raise SystemExit(f"{code}: missing {missing[:12]} extra {extra[:12]}")
    return data


def prefix(code: str) -> str:
    return "" if code == "en" else f"/{code}"


def page_path(code: str, page: str) -> str:
    base = prefix(code)
    if page == "home":
        return f"{base}/" if base else "/"
    return f"{base}/{page}"


def abs_url(code: str, page: str) -> str:
    return ORIGIN + page_path(code, page)


def out_file(code: str, page: str) -> Path:
    if code == "en":
        if page == "home":
            return ROOT / "index.html"
        return ROOT / page / "index.html"
    if page == "home":
        return ROOT / code / "index.html"
    return ROOT / code / page / "index.html"


def e(text: str) -> str:
    return html.escape(text, quote=True)


ACTIVE_LANG = "en"
HTML_TAG = re.compile(r"(<[^>]+>)")
HTML_ENTITY = re.compile(r"&[A-Za-z]+;|&#\d+;")
_L = r"A-Za-z0-9\u00C0-\u024F"
LTR_RUN = re.compile(
    rf"[{_L}](?:[{_L}+./:@_'\-]*[{_L}+.,])?"
    rf"(?:[ ]+[{_L}](?:[{_L}+./:@_'\-]*[{_L}+.,])?)*"
)


def isolate_ltr_html(fragment: str) -> str:
    """Keep Latin brand names, numbers and URLs readable in Arabic."""

    def isolate_text(text: str) -> str:
        held: list[str] = []

        def hold(match: re.Match[str]) -> str:
            held.append(match.group(0))
            return f"\x00{len(held) - 1}\x00"

        tmp = HTML_ENTITY.sub(hold, text)
        def wrap_ltr(match: re.Match[str]) -> str:
            text = match.group(0)
            cls = "ltr ltr-block" if len(text) > 24 else "ltr"
            return f'<span class="{cls}">{text}</span>'

        tmp = LTR_RUN.sub(wrap_ltr, tmp)
        for i, entity in enumerate(held):
            tmp = tmp.replace(f"\x00{i}\x00", entity)
        return tmp

    return "".join(part if part.startswith("<") else isolate_text(part) for part in HTML_TAG.split(fragment))


def t(s: dict, key: str) -> str:
    """Return a string that may already contain safe markup."""
    value = s[key]
    if ACTIVE_LANG == "ar":
        return isolate_ltr_html(value)
    return value


def hreflang_tags(page: str) -> str:
    lines = []
    for code, *_ in LANGS:
        lines.append(f'  <link rel="alternate" hreflang="{code}" href="{abs_url(code, page)}">')
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{abs_url("en", page)}">')
    return "\n".join(lines)


def font_links(code: str, pack: str | None) -> str:
    bits = [
        '  <link rel="preload" href="/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>',
    ]
    if code in {"pl", "tr", "vi"}:
        bits.append('  <link rel="preload" href="/fonts/outfit-latin-ext.woff2" as="font" type="font/woff2" crossorigin>')
    if pack == "cyrillic":
        bits.append('  <link rel="preload" href="/fonts/noto-sans-cyrillic.woff2" as="font" type="font/woff2" crossorigin>')
        bits.append('  <link rel="stylesheet" href="/css/font-cyrillic.css">')
    elif pack == "arabic":
        bits.append('  <link rel="preload" href="/fonts/noto-sans-arabic.woff2" as="font" type="font/woff2" crossorigin>')
        bits.append('  <link rel="stylesheet" href="/css/font-arabic.css">')
    elif pack == "devanagari":
        bits.append('  <link rel="preload" href="/fonts/noto-sans-devanagari.woff2" as="font" type="font/woff2" crossorigin>')
        bits.append('  <link rel="stylesheet" href="/css/font-devanagari.css">')
    elif pack == "thai":
        bits.append('  <link rel="preload" href="/fonts/noto-sans-thai.woff2" as="font" type="font/woff2" crossorigin>')
        bits.append('  <link rel="stylesheet" href="/css/font-thai.css">')
    elif pack == "viet":
        bits.append('  <link rel="preload" href="/fonts/noto-sans-viet.woff2" as="font" type="font/woff2" crossorigin>')
        bits.append('  <link rel="stylesheet" href="/css/font-viet.css">')
    return "\n".join(bits)


def lang_switcher(current: str, page: str, label: str) -> str:
    current_name = next(n for c, _, _, n, _, _ in LANGS if c == current)
    items = []
    for code, html_lang, _, name, _, _ in LANGS:
        href = page_path(code, page)
        current_attr = ' aria-current="page"' if code == current else ""
        items.append(
            f'        <li><a href="{href}" hreflang="{code}" lang="{html_lang}"{current_attr}>{e(name)}</a></li>'
        )
    lis = "\n".join(items)
    return f"""      <details class="lang">
        <summary aria-label="{e(label)}">{e(current_name)}</summary>
        <ul>
{lis}
        </ul>
      </details>"""


def footer(code: str, page: str, s: dict) -> str:
    home = page_path(code, "home")
    return f"""    <footer class="site-footer">
      <div class="wrap footer-inner">
        <div class="footer-brand">
          <span class="wordmark"><b>tvz</b> <span>remote</span></span>
          <span>{t(s, "footer_family")}</span>
          <span class="legal-note">{t(s, "footer_legal")}</span>
        </div>
        <nav class="nav-foot" aria-label="{e(s["footer_nav"])}">
          <a href="{page_path(code, "support")}">{t(s, "nav_help")}</a>
          <a href="{page_path(code, "privacy")}">{t(s, "footer_privacy")}</a>
          <a href="{page_path(code, "terms")}">{t(s, "footer_terms")}</a>
          <a href="mailto:hello@tvzremote.app">hello@tvzremote.app</a>
{lang_switcher(code, page, s["lang_label"])}
        </nav>
      </div>
    </footer>"""


def head_common(code: str, html_lang: str, og_locale: str, direction: str, pack: str | None,
                title: str, desc: str, page: str, extra_css_preload: bool = True) -> str:
    canon = abs_url(code, page)
    css_preload = '  <link rel="preload" href="/css/site.css" as="style">\n' if extra_css_preload else ""
    return f"""<!doctype html>
<html lang="{html_lang}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{canon}">
{hreflang_tags(page)}
  <meta name="theme-color" content="#2A1B17">
  <link rel="icon" href="/assets/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180">
{font_links(code, pack)}
{css_preload}  <link rel="stylesheet" href="/css/site.css">
  <!-- Enable after the App Store listing has an app id:
  <meta name="apple-itunes-app" content="app-id=APP_ID">
  -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="tvz remote">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:url" content="{canon}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:image" content="https://tvzremote.app/assets/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="https://tvzremote.app/assets/og.png">
"""


CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFC93C" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>'


def faq_jsonld(s: dict, desc: str, url: str) -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": "tvz remote",
                "operatingSystem": "iOS",
                "applicationCategory": "UtilitiesApplication",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "url": url,
                "description": desc,
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": s[f"faq_{i}_q"],
                        "acceptedAnswer": {"@type": "Answer", "text": s[f"faq_{i}_a"]},
                    }
                    for i in range(1, 5)
                ],
            },
        ],
    }
    dumped = json.dumps(graph, ensure_ascii=False, indent=2)
    indented = "\n".join("  " + line if line else line for line in dumped.splitlines())
    return f'  <script type="application/ld+json">\n{indented}\n  </script>\n'


def render_home(code: str, html_lang: str, og_locale: str, direction: str, pack: str | None, s: dict) -> str:
    url = abs_url(code, "home")
    support = page_path(code, "support")
    head = head_common(code, html_lang, og_locale, direction, pack, s["home_title"], s["home_desc"], "home")
    og_alt = f'  <meta property="og:image:alt" content="{e(s["og_alt"])}">\n'
    # insert og:image:alt after og:image:height — already closed twitter; add after og image block via replace
    head = head.replace(
        '  <meta name="twitter:card" content="summary_large_image">',
        f'  <meta property="og:image:alt" content="{e(s["og_alt"])}">\n  <meta name="twitter:card" content="summary_large_image">',
    )
    return f"""{head}{faq_jsonld(s, s["home_desc"], url)}</head>
<body>
  <a class="skip" href="#main">{t(s, "skip")}</a>
  <div class="page">
    <header class="wrap site-header">
      <a class="brand" href="#top" aria-label="{e(s["home_aria"])}">
        <img src="/assets/logo.svg" width="40" height="40" alt="">
        <span class="wordmark"><b>tvz</b> <span>remote</span></span>
      </a>
      <nav class="nav-main" aria-label="{e(s["nav_main"])}">
        <a class="hide-sm" href="#photos">{t(s, "nav_features")}</a>
        <a class="hide-sm" href="#pricing">{t(s, "nav_pricing")}</a>
        <a class="hide-sm" href="{support}">{t(s, "nav_help")}</a>
{lang_switcher(code, "home", s["lang_label"])}
        <a class="btn btn-coral" href="[APP STORE LINK]">{t(s, "nav_download")}</a>
      </nav>
    </header>

    <main id="main">
      <section id="top" class="wrap hero">
        <div class="hero-copy">
          <h1>{t(s, "hero_h1")}</h1>
          <p class="lede">{t(s, "hero_lede")}</p>
          <div class="hero-actions">
            <a class="btn btn-coral btn-lg" href="[APP STORE LINK]">{t(s, "cta_store")}</a>
            <span class="btn btn-surface"><span>{t(s, "cta_play")}</span></span>
            <a class="btn btn-surface" href="#how">{t(s, "cta_how")}</a>
          </div>
          <ul class="checks">
            <li>{CHECK}{t(s, "check_free")}</li>
            <li>{CHECK}{t(s, "check_account")}</li>
            <li>{CHECK}{t(s, "check_try")}</li>
          </ul>
        </div>
        <div class="hero-phone">
          <div class="hero-glow" aria-hidden="true"></div>
          <div class="phone phone-hero" aria-hidden="true" dir="ltr">
            <div class="phone-screen">
              <div class="rs">
                <div class="rs-top">
                  <div class="rs-status"><span class="dot"></span><span>{t(s, "mock_status")}</span></div>
                  <div class="rs-gear">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"></path></svg>
                  </div>
                </div>
                <div style="flex:1"></div>
                <div class="rs-apps">
                  <div class="rs-app">netflix</div>
                  <div class="rs-app">youtube</div>
                  <div class="rs-app">prime video</div>
                  <div class="rs-plus">+</div>
                </div>
                <div class="rs-row">
                  <div class="rs-circle power"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 3v9"></path><path d="M6.3 6.6a8 8 0 1 0 11.4 0"></path></svg></div>
                  <div class="rs-circle"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11 12 4l9 7"></path><path d="M5 10v10h14V10"></path><path d="M10 20v-6h4v6"></path></svg></div>
                  <div class="rs-circle"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 14 4 9l5-5"></path><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"></path></svg></div>
                </div>
                <div class="rs-dpad-row">
                  <div class="rs-vol">+<small>vol</small>−</div>
                  <div class="rs-pad">
                    <svg style="left:101px;top:16px" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 15 6-6 6 6"></path></svg>
                    <svg style="left:101px;top:186px" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"></path></svg>
                    <svg style="left:16px;top:101px" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"></path></svg>
                    <svg style="left:186px;top:101px" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"></path></svg>
                    <div class="rs-ok">ok</div>
                  </div>
                  <div class="rs-ch">
                    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 15 6-6 6 6"></path></svg>
                    <small>ch</small>
                    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"></path></svg>
                  </div>
                </div>
                <div class="rs-row">
                  <div class="rs-circle"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4z"></path><path d="m22 9-6 6"></path><path d="m16 9 6 6"></path></svg></div>
                  <div class="rs-circle"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5v14l9-7z"></path><path d="M16 5v14"></path><path d="M20 5v14"></path></svg></div>
                  <div class="rs-circle"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="6" width="20" height="12" rx="2"></rect><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M8 14h8"></path></svg></div>
                </div>
                <div class="rs-modes"><span class="on">{t(s, "mock_pad")}</span><span>{t(s, "mock_touchpad")}</span></div>
              </div>
            </div>
          </div>
          <div class="badge badge-hero">{t(s, "badge_connected")}</div>
        </div>
      </section>

      <section class="marquee-band" aria-label="{e(s["brands_aria"])}">
        <div class="marquee">
          <span>samsung</span><span>✦</span><span>lg</span><span>✦</span><span>roku</span><span>✦</span><span>fire tv</span><span>✦</span><span>google tv</span><span>✦</span><span>android tv</span><span>✦</span><span>sony</span><span>✦</span><span>tcl</span><span>✦</span><span>hisense</span><span>✦</span><span>vizio</span><span>✦</span>
          <span aria-hidden="true">samsung</span><span aria-hidden="true">✦</span><span aria-hidden="true">lg</span><span aria-hidden="true">✦</span><span aria-hidden="true">roku</span><span aria-hidden="true">✦</span><span aria-hidden="true">fire tv</span><span aria-hidden="true">✦</span><span aria-hidden="true">google tv</span><span aria-hidden="true">✦</span><span aria-hidden="true">android tv</span><span aria-hidden="true">✦</span><span aria-hidden="true">sony</span><span aria-hidden="true">✦</span><span aria-hidden="true">tcl</span><span aria-hidden="true">✦</span><span aria-hidden="true">hisense</span><span aria-hidden="true">✦</span><span aria-hidden="true">vizio</span><span aria-hidden="true">✦</span>
        </div>
      </section>

      <section class="wrap problem">
        <p class="kicker">{t(s, "problem_kicker")}</p>
        <h2>{t(s, "problem_h2")}</h2>
        <p>{t(s, "problem_p")}</p>
      </section>

      <section class="band">
        <div class="wrap lock-layout">
          <div class="lock-phone">
            <div class="phone phone-lock" aria-hidden="true" dir="ltr">
              <div class="phone-clip">
                <div class="phone-screen">
                  <div class="ls">
                    <div class="ls-date">{t(s, "lock_date")}</div>
                    <div class="ls-time">9:41</div>
                    <div style="flex:1"></div>
                    <div class="ls-card">
                      <div class="ls-card-top">
                        <img src="/assets/logo.svg" width="28" height="28" alt="">
                        <span class="ls-name">{t(s, "lock_name")}</span>
                        <span class="ls-conn"><span class="dot"></span>{t(s, "lock_conn")}</span>
                      </div>
                      <div class="ls-keys row1">
                        <div class="ls-key">{t(s, "lock_vol_down")}</div>
                        <div class="ls-key">{t(s, "lock_vol_up")}</div>
                        <div class="ls-key">{t(s, "lock_mute")}</div>
                        <div class="ls-key">▶︎ ❚❚</div>
                        <div class="ls-key power">{t(s, "lock_power")}</div>
                      </div>
                      <div class="ls-keys row2">
                        <div class="ls-key">{t(s, "lock_back")}</div>
                        <div class="ls-key">▲</div>
                        <div class="ls-key">ok</div>
                        <div class="ls-key">▼</div>
                        <div class="ls-key">{t(s, "lock_home")}</div>
                      </div>
                    </div>
                    <div class="ls-bottom">
                      <div class="ls-fab power"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 3v9"></path><path d="M6.3 6.6a8 8 0 1 0 11.4 0"></path></svg></div>
                      <div class="ls-fab"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFF4E6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9a2 2 0 0 1 2-2h2l2-3h6l2 3h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><circle cx="12" cy="13" r="3.5"></circle></svg></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div class="lock-copy">
            <h2>{t(s, "lock_h2")}</h2>
            <p>{t(s, "lock_p")}</p>
            <div class="feat-grid">
              <div class="feat"><h3>{t(s, "feat_vol_h")}</h3><p>{t(s, "feat_vol_p")}</p></div>
              <div class="feat"><h3>{t(s, "feat_play_h")}</h3><p>{t(s, "feat_play_p")}</p></div>
              <div class="feat"><h3>{t(s, "feat_power_h")}</h3><p>{t(s, "feat_power_p")}</p></div>
              <div class="feat"><h3>{t(s, "feat_cc_h")}</h3><p>{t(s, "feat_cc_p")}</p></div>
            </div>
          </div>
        </div>
      </section>

      <section id="photos" class="wrap section photos">
        <div class="photos-head">
          <h2>{t(s, "photos_h2")}</h2>
          <p class="intro">{t(s, "photos_intro")}</p>
        </div>
        <div class="tv-stage">
          <div class="tv">
            <svg viewBox="0 0 160 90" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{e(s["photos_alt"])}"><rect width="160" height="90" fill="#4A3530"></rect><circle cx="112" cy="30" r="13" fill="#FFC93C"></circle><path d="M0 70 Q30 44 62 62 T120 56 T160 60 V90 H0 Z" fill="#FF5B4A"></path><path d="M0 80 Q40 64 86 76 T160 72 V90 H0 Z" fill="#3A2621"></path></svg>
            <div class="tv-dots" aria-hidden="true"><span></span><span></span><span></span></div>
          </div>
          <div class="tv-stand" aria-hidden="true"></div>
          <div class="badge badge-tv hide-sm">{t(s, "badge_sent")}</div>
        </div>
        <div class="pills">
          <span>{t(s, "pill_gtv")}</span>
          <span>{t(s, "pill_cast")}</span>
          <span>{t(s, "pill_lg")}</span>
          <span>{t(s, "pill_fire")}</span>
          <span>{t(s, "pill_airplay")}</span>
        </div>
      </section>

      <section class="band">
        <div class="wrap more">
          <h2>{t(s, "more_h2")}</h2>
          <div class="chips">
            <span class="chip chip-lg chip-cream">{t(s, "chip_keyboard")}</span>
            <span class="chip chip-ink">{t(s, "chip_netflix")}</span>
            <span class="chip chip-raise r1">{t(s, "chip_touch")}</span>
            <span class="chip chip-ink">{t(s, "chip_find")}</span>
            <span class="chip chip-lg chip-sun">{t(s, "chip_house")}</span>
            <span class="chip chip-raise">{t(s, "chip_apps")}</span>
            <span class="chip chip-ink r2">{t(s, "chip_haptic")}</span>
            <span class="chip chip-raise">{t(s, "chip_siri")}</span>
            <span class="chip chip-ink r3">{t(s, "chip_widgets")}</span>
            <span class="chip chip-raise">{t(s, "chip_ipad")}</span>
            <span class="chip chip-ink">{t(s, "chip_dark")}</span>
            <span class="chip chip-lg chip-coral">{t(s, "chip_privacy")}</span>
          </div>
        </div>
      </section>

      <section id="how" class="wrap section how">
        <h2>{t(s, "how_h2")}</h2>
        <ol class="steps">
          <li><span class="num n1">1</span><h3>{t(s, "how_1_h")}</h3><p>{t(s, "how_1_p")}</p></li>
          <li><span class="num n2">2</span><h3>{t(s, "how_2_h")}</h3><p>{t(s, "how_2_p")}</p></li>
          <li><span class="num n3">3</span><h3>{t(s, "how_3_h")}</h3><p>{t(s, "how_3_p")}</p></li>
        </ol>
      </section>

      <section id="pricing" class="band">
        <div class="wrap pricing">
          <h2>{t(s, "price_h2")}</h2>
          <div class="price-row">
            <div class="price-line hide-sm" aria-hidden="true"></div>
            <div class="price"><i style="background:#36C9A0"></i><p class="when">{t(s, "price_1_when")}</p><h3>{t(s, "price_1_h")}</h3><p>{t(s, "price_1_p")}</p></div>
            <div class="price"><i style="background:#FFC93C"></i><p class="when">{t(s, "price_2_when")}</p><h3>{t(s, "price_2_h")}</h3><p>{t(s, "price_2_p")}</p></div>
            <div class="price"><i style="background:#FF5B4A"></i><p class="when">{t(s, "price_3_when")}</p><h3>{t(s, "price_3_h")}</h3><p>{t(s, "price_3_p")}</p></div>
          </div>
          <p class="fine">{t(s, "price_fine")}</p>
        </div>
      </section>

      <section class="wrap faq">
        <h2>{t(s, "faq_h2")}</h2>
        <div class="faq-list">
          <details open>
            <summary>{t(s, "faq_1_q")}</summary>
            <p>{t(s, "faq_1_a")}</p>
          </details>
          <details open>
            <summary>{t(s, "faq_2_q")}</summary>
            <p>{t(s, "faq_2_a")}</p>
          </details>
          <details open>
            <summary>{t(s, "faq_3_q")}</summary>
            <p>{t(s, "faq_3_a")}</p>
          </details>
          <details open>
            <summary>{t(s, "faq_4_q")}</summary>
            <p>{t(s, "faq_4_a")}</p>
          </details>
          <a class="more-help" href="{support}">{t(s, "faq_more")}</a>
        </div>
      </section>

      <section class="wrap cta-wrap">
        <div class="cta">
          <div class="cta-sun" aria-hidden="true"></div>
          <h2>{t(s, "cta_h2")}</h2>
          <a class="btn btn-ink" href="[APP STORE LINK]">{t(s, "cta_btn")}</a>
        </div>
      </section>
    </main>

{footer(code, "home", s)}
  </div>
</body>
</html>
"""


def inner_header(code: str, s: dict, page: str, narrow: bool) -> str:
    home = page_path(code, "home")
    narrow_cls = " narrow" if narrow else ""
    return f"""    <header class="wrap site-header inner-header{narrow_cls}">
      <a class="brand brand-sm" href="{home}" aria-label="{e(s["home_aria"])}">
        <img src="/assets/logo.svg" width="36" height="36" alt="">
        <span class="wordmark"><b>tvz</b> <span>remote</span></span>
      </a>
      <div class="inner-tools">
{lang_switcher(code, page, s["lang_label"])}
        <a class="back" href="{home}">{t(s, "back_home")}</a>
      </div>
    </header>"""


def render_support(code, html_lang, og_locale, direction, pack, s) -> str:
    head = head_common(code, html_lang, og_locale, direction, pack, s["support_title"], s["support_desc"], "support", extra_css_preload=False)
    privacy = page_path(code, "privacy")
    terms = page_path(code, "terms")
    return f"""{head}</head>
<body>
  <a class="skip" href="#main">{t(s, "skip")}</a>
  <div class="inner">
{inner_header(code, s, "support", False)}
    <main id="main" class="wrap inner-main inner-header">
      <div>
        <h1>{t(s, "support_h1")}</h1>
        <p class="sub" style="margin-top:16px">{t(s, "support_sub")}</p>
      </div>
      <div class="contact-card">
        <div style="flex:1 1 360px;min-width:0">
          <h2>{t(s, "support_write_h")}</h2>
          <p>{t(s, "support_write_p")}</p>
        </div>
        <a class="btn btn-coral" href="mailto:hello@tvzremote.app" style="font-size:17px;padding:14px 26px;min-height:52px">hello@tvzremote.app</a>
      </div>

      <section class="help-group">
        <h2>{t(s, "help_connecting")}</h2>
        <details>
          <summary>{t(s, "help_tv_missing_q")}</summary>
          <p>{t(s, "help_tv_missing_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_reconnect_q")}</summary>
          <p>{t(s, "help_reconnect_a")}</p>
        </details>
      </section>

      <section class="help-group">
        <h2>{t(s, "help_brand")}</h2>
        <details>
          <summary>{t(s, "help_samsung_q")}</summary>
          <p>{t(s, "help_samsung_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_lg_q")}</summary>
          <p>{t(s, "help_lg_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_roku_q")}</summary>
          <p>{t(s, "help_roku_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_fire_q")}</summary>
          <p>{t(s, "help_fire_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_android_q")}</summary>
          <p>{t(s, "help_android_a")}</p>
        </details>
      </section>

      <section class="help-group">
        <h2>{t(s, "help_purchases")}</h2>
        <details>
          <summary>{t(s, "help_restore_q")}</summary>
          <p>{t(s, "help_restore_a")}</p>
        </details>
        <details>
          <summary>{t(s, "help_cancel_q")}</summary>
          <p>{t(s, "help_cancel_a")}</p>
        </details>
      </section>

      <p class="inner-links"><a href="{privacy}">{t(s, "footer_privacy")}</a> · <a href="{terms}">{t(s, "footer_terms")}</a> · {t(s, "support_links_subs")}</p>
    </main>
{footer(code, "support", s)}
  </div>
</body>
</html>
"""


def legal_bind(s: dict, key: str) -> str:
    text = s.get(key) or ""
    if not text:
        return ""
    return f'      <p class="bind-note">{text}</p>\n'


def render_privacy(code, html_lang, og_locale, direction, pack, s) -> str:
    head = head_common(code, html_lang, og_locale, direction, pack, s["privacy_title"], s["privacy_desc"], "privacy", extra_css_preload=False)
    sections = "\n".join(
        f"""      <section>
        <h2>{t(s, f"privacy_{i}_h")}</h2>
        <p>{t(s, f"privacy_{i}_p")}</p>
      </section>"""
        for i in range(1, 11)
    )
    return f"""{head}</head>
<body>
  <a class="skip" href="#main">{t(s, "skip")}</a>
  <div class="inner">
{inner_header(code, s, "privacy", True)}
    <main id="main" class="wrap inner-main legal">
      <div>
        <h1>{t(s, "privacy_h1")}</h1>
        <p class="updated" style="margin-top:12px">{t(s, "privacy_updated")}</p>
      </div>
{legal_bind(s, "privacy_bind")}      <div class="short">
        <p>{t(s, "privacy_short")}</p>
      </div>
{sections}
    </main>
{footer(code, "privacy", s)}
  </div>
</body>
</html>
"""


def render_terms(code, html_lang, og_locale, direction, pack, s) -> str:
    head = head_common(code, html_lang, og_locale, direction, pack, s["terms_title"], s["terms_desc"], "terms", extra_css_preload=False)
    sections = "\n".join(
        f"""      <section>
        <h2>{t(s, f"terms_{i}_h")}</h2>
        <p>{t(s, f"terms_{i}_p")}</p>
      </section>"""
        for i in range(1, 11)
    )
    return f"""{head}</head>
<body>
  <a class="skip" href="#main">{t(s, "skip")}</a>
  <div class="inner">
{inner_header(code, s, "terms", True)}
    <main id="main" class="wrap inner-main legal">
      <div>
        <h1>{t(s, "terms_h1")}</h1>
        <p class="updated" style="margin-top:12px">{t(s, "terms_updated")}</p>
      </div>
{legal_bind(s, "terms_bind")}      <div class="short">
        <p>{t(s, "terms_short")}</p>
      </div>
{sections}
    </main>
{footer(code, "terms", s)}
  </div>
</body>
</html>
"""


def render_404(s: dict) -> str:
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(s["notfound_title"])}</title>
  <meta name="description" content="{e(s["notfound_desc"])}">
  <meta name="robots" content="noindex">
  <meta name="theme-color" content="#2A1B17">
  <link rel="icon" href="/assets/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180">
  <link rel="preload" href="/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/css/site.css">
</head>
<body>
  <a class="skip" href="#main">{t(s, "skip")}</a>
  <div class="not-found">
    <header class="wrap site-header">
      <a class="brand" href="/" aria-label="{e(s["home_aria"])}">
        <img src="/assets/logo.svg" width="40" height="40" alt="">
        <span class="wordmark"><b>tvz</b> <span>remote</span></span>
      </a>
      <div class="inner-tools">
{lang_switcher("en", "home", s["lang_label"])}
        <a class="back" href="/">{t(s, "back_home")}</a>
      </div>
    </header>
    <main id="main" class="wrap">
      <p class="kicker">404</p>
      <h1>{t(s, "notfound_h1")}</h1>
      <p class="lede">{t(s, "notfound_lede")}</p>
      <div class="hero-actions">
        <a class="btn btn-coral btn-lg" href="/">{t(s, "notfound_back")}</a>
        <a class="btn btn-surface" href="/support">{t(s, "nav_help")}</a>
      </div>
    </main>
{footer("en", "home", s)}
  </div>
</body>
</html>
"""


def write_sitemap() -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for page in PAGES:
        for code, *_ in LANGS:
            lines.append("  <url>")
            lines.append(f"    <loc>{abs_url(code, page)}</loc>")
            for alt, *_ in LANGS:
                lines.append(
                    f'    <xhtml:link rel="alternate" hreflang="{alt}" href="{abs_url(alt, page)}"/>'
                )
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("en", page)}"/>'
            )
            lines.append("  </url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    with (I18N / "en.json").open(encoding="utf-8") as f:
        load_strings.en_keys = set(json.load(f).keys())

    renderers = {
        "home": render_home,
        "support": render_support,
        "privacy": render_privacy,
        "terms": render_terms,
    }
    global ACTIVE_LANG
    en_strings = None
    for code, html_lang, og_locale, _name, direction, pack in LANGS:
        ACTIVE_LANG = code
        s = load_strings(code)
        if code == "en":
            en_strings = s
        for page, renderer in renderers.items():
            path = out_file(code, page)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(renderer(code, html_lang, og_locale, direction, pack, s), encoding="utf-8")
            print("wrote", path.relative_to(ROOT))
    ACTIVE_LANG = "en"
    (ROOT / "404.html").write_text(render_404(en_strings), encoding="utf-8")
    write_sitemap()
    gitkeep = ROOT / "pl" / ".gitkeep"
    if gitkeep.exists():
        gitkeep.unlink()
    print("done")


if __name__ == "__main__":
    main()
