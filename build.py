"""Builds the storefront in every language: src/page.html + i18n/<code>.json -> index.html (English) and <code>/index.html.

    python build.py            write every page, print any string a language is still missing (English is used for it)

Edit text in i18n/en.json (and the same key in the other languages), the layout in src/page.html, never the built pages.
After building, rebuild the Sigma Labs copy: python ../sigmalabs-tools/make.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# (code, html lang, path, name in its own language)
LANGS = [
    ("en", "en", "/", "English"),
    ("zh", "zh-Hans", "/zh/", "简体中文"),
    ("ja", "ja", "/ja/", "日本語"),
    ("ko", "ko", "/ko/", "한국어"),
    ("es", "es", "/es/", "Español"),
    ("pt-br", "pt-BR", "/pt-br/", "Português (Brasil)"),
    ("de", "de", "/de/", "Deutsch"),
    ("fr", "fr", "/fr/", "Français"),
    ("ru", "ru", "/ru/", "Русский"),
]
SITE = "https://aaronstools.dev"
ICONS = {}
LI_CARD = ('<span class="li-card{side}" aria-hidden="true"><img class="li-banner" src="/img/li-banner.jpg?v=2" alt="">'
           '<img class="li-photo" src="/img/li-photo.jpg" alt=""><span class="li-body"><b>Aaron Frost</b>'
           '<span>Software Engineer, Ex-Blizzard | Founder</span><span class="li-muted">Oregon State University &middot; 500+ connections</span>'
           '<span class="li-foot">LinkedIn</span></span></span>')
PAY = ('<div class="pay center" role="img" aria-label="{label}"><img class="wide" src="/img/pay/visa.svg" alt="" width="24" height="24">'
       '<img src="/img/pay/mastercard.svg" alt="" width="24" height="24"><img src="/img/pay/americanexpress.svg" alt="" width="24" height="24">'
       '<span class="apay"><img src="/img/pay/apple.svg" alt="" width="24" height="24">Pay</span>'
       '<img class="wide" src="/img/pay/googlepay.svg" alt="" width="24" height="24"><img class="sq" src="/img/pay/stripe.svg" alt="" width="24" height="24"></div>')


def icons():
    """img/icons/*.svg inlined so they take the text colour: lu-* = Lucide line icons, si-* = Simple Icons brand marks."""
    import re
    out = {}
    folder = os.path.join(HERE, "img", "icons")
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".svg"):
            continue
        with open(os.path.join(folder, f), encoding="utf-8") as fh:
            svg = fh.read()
        svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
        svg = re.sub(r"<title>.*?</title>", "", svg)
        inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
        inner = re.sub(r"\s+", " ", inner).strip()
        if f.startswith("si-"):
            out[f[:-4]] = f'<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">{inner}</svg>'
        else:
            out[f[:-4]] = ('<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
                           f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{inner}</svg>')
    return out


def short_hash(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def main():
    with open(os.path.join(HERE, "src", "page.html"), encoding="utf-8") as f:
        page = f.read()
    with open(os.path.join(HERE, "i18n", "en.json"), encoding="utf-8") as f:
        en = json.load(f)
    pages_json = json.dumps({code: path for code, _, path, _ in LANGS}, ensure_ascii=False).replace('"', "'")
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{hl}" href="{SITE}{path}">' for _, hl, path, _ in LANGS)
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    css_v, js_v, field_v = short_hash("style.css"), short_hash("flood.js"), short_hash("field.js")
    with open(os.path.join(HERE, "pricing.json"), encoding="utf-8") as f:
        pricing = json.load(f)
    pricing_json = json.dumps({"base": pricing["base"], "tiers": [{k: t[k] for k in ("price", "countries", "links")} for t in pricing["tiers"]]},
                              separators=(",", ":"))
    global ICONS
    ICONS = icons()
    gaps = 0
    for code, hl, path, name in LANGS:
        src = os.path.join(HERE, "i18n", code + ".json")
        strings = dict(en)
        if code != "en":
            if os.path.isfile(src):
                with open(src, encoding="utf-8") as f:
                    mine = json.load(f)
                missing = [k for k in en if k not in mine]
                extra = [k for k in mine if k not in en]
                if missing or extra:
                    print(f"{code}: {len(missing)} missing {missing[:6]}" + (f", {len(extra)} unknown {extra[:6]}" if extra else ""))
                    gaps += len(missing)
                strings.update({k: v for k, v in mine.items() if k in en})
            else:
                print(f"{code}: no i18n/{code}.json yet, English for now")
                gaps += len(en)
        values = {k: str(v).replace('"', "&quot;") for k, v in strings.items()}
        values.update({
            "html_lang": hl, "code": code, "path": path, "hreflang": hreflang, "pages_json": pages_json,
            "lang_links": "".join(f'<a href="{p}" data-lang="{c}" role="menuitem" lang="{h}"{" class='on'" if c == code else ""}>{n}</a>' for c, h, p, n in LANGS),
            "lang_name": name,
            "li_card_right": LI_CARD.format(side=" right"), "li_card_left": LI_CARD.format(side=""),
            "pay_row": PAY.format(label=values["pay_label"]),
            "pay_inline": PAY.format(label=values["pay_label"]).replace('class="pay center"', 'class="pay inline"'),
            "css_v": css_v, "js_v": js_v, "field_v": field_v, "pricing_json": pricing_json,
            "product_brand": values["product_name"].split(" - ", 1)[0], "product_tier": values["product_name"].split(" - ", 1)[-1],
        })
        out = page
        import re
        out = re.sub(r"\{\{hrs:([0-9.]+)\}\}", lambda m: values["rev_hrs"].replace("{h}", m.group(1)), out)  # Steam's hours line
        for k, v in values.items():  # the text first, so a string may carry an icon ({{icon:si-claude}} in a heading)
            out = out.replace("{{" + k + "}}", v)
        for k, v in ICONS.items():
            out = out.replace("{{icon:" + k + "}}", v)
            out = out.replace("{{icon_raw:" + k + "}}", v[v.index(">") + 1:v.rindex("</svg>")])
        if "{{" in out:
            left = out[out.index("{{"):out.index("{{") + 40]
            sys.exit(f"{code}: a placeholder has no value: {left}")
        dest = os.path.join(HERE, path.strip("/"), "index.html") if path != "/" else os.path.join(HERE, "index.html")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
    print(f"built {len(LANGS)} languages" + (f", {gaps} strings still in English" if gaps else ""))


if __name__ == "__main__":
    main()
