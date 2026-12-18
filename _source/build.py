#!/usr/bin/env python3
"""Build the Woodland Sawmills & Furniture static site (English + Malayalam).

    python3 build.py [OUTPUT_DIR] [--explicit]

--explicit makes internal links end in index.html (for hosts that do not
serve folder index pages). SITE_URL: set once the domain is known; it is used
for canonical/hreflang URLs and sitemap.xml.
"""
import datetime, html, json, os, shutil, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import BIZ, UI, META, FAQ, L

SITE_URL = "https://farisi07.github.io/woodland"          # e.g. "https://www.example.com" once the domain is confirmed
HERE = os.path.dirname(os.path.abspath(__file__))
ASSET_SRC = os.path.join(HERE, "assets")
OUT = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(HERE, "..", "woodland-site")))
EXPLICIT = "--explicit" in sys.argv
YEARS = f"{datetime.date.today().year - BIZ['founded']}+"
PAGES = [s for s, _ in UI["nav"]]

e = html.escape

class Ctx:
    def __init__(self, lang, slug):
        self.lang, self.slug = lang, slug
        depth = (1 if lang == "ml" else 0) + (1 if slug else 0)
        self.root = "../" * depth
    def t(self, en, ml=None):
        if isinstance(en, dict):
            return en[self.lang]
        return ml if (self.lang == "ml" and ml is not None) else en
    def href(self, slug, lang=None):
        lang = lang or self.lang
        p = self.root + ("ml/" if lang == "ml" else "") + (slug + "/" if slug else "")
        if EXPLICIT:
            p += "index.html"
        return p or "./"
    def a(self, path):
        return self.root + "assets/" + path
    def wa(self, msg=None):
        return f"https://wa.me/{BIZ['wa']}?text=" + urllib.parse.quote(msg or self.t(UI["wa_msg"]))

def abs_url(lang, slug):
    return SITE_URL + "/" + ("ml/" if lang == "ml" else "") + (slug + "/" if slug else "")

# ---------------------------------------------------------------- icons
ICONS = open(os.path.join(HERE, "icons.svg")).read()
def ic(name, cls=""):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'

# ---------------------------------------------------------------- shared blocks
def head(c, title, desc, jsonld):
    fonts = ("family=Playfair+Display:wght@600;700&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700"
             "&family=Noto+Sans+Malayalam:wght@400;500;600;700&family=Noto+Serif+Malayalam:wght@600;700&display=swap")
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_url(l, c.slug)}">' for l in ("en", "ml"))
    alt += f'<link rel="alternate" hreflang="x-default" href="{abs_url("en", c.slug)}">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="{'ml' if c.lang=='ml' else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{abs_url(c.lang, c.slug)}">
{alt}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:image" content="{c.a('hero.jpg')}">
<meta name="theme-color" content="#292724">
<link rel="icon" type="image/png" href="{c.a('favicon.png')}">
<link rel="stylesheet" href="{c.a('woodland-loader.css')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}" rel="stylesheet">
<link rel="stylesheet" href="{c.a('site.css')}">
{ld}
</head>
<body>
"""

def header(c):
    links = "".join(
        f'<a href="{c.href(s)}"{" class=\"on\" aria-current=\"page\"" if s == c.slug else ""}>{e(c.t(lbl))}</a>'
        for s, lbl in UI["nav"])
    other = "ml" if c.lang == "en" else "en"
    lang_sw = (f'<a class="lang" href="{c.href(c.slug, other)}" hreflang="{other}" lang="{other}">'
               + ('<b>EN</b> | <span>മലയാളം</span>' if c.lang == "en" else '<span class="ml-b">മലയാളം</span> | <b class="en-off">EN</b>')
               + '</a>')
    return f"""<a class="skip" href="#main">{c.t('Skip to content','ഉള്ളടക്കത്തിലേക്ക് പോകുക')}</a>
<header>
  <div class="wrap nav">
    <a href="{c.href('')}" class="brand" aria-label="{e(c.t(BIZ['name_en'], BIZ['name_ml']))}"><img src="{c.a('logo-white.png')}" alt="Wood Land" width="1100" height="481"><small>{e(c.t(UI['sub']))}</small></a>
    <nav class="menu" id="menu" aria-label="Main">{links}</nav>
    <div class="right">
      {lang_sw}
      <button class="burger" aria-label="{c.t(UI['menu'])}" aria-controls="menu" aria-expanded="false"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>
"""

def page_hero(c, h1, sub, img, pos="50% 50%"):
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{c.href("")}">{c.t(UI["home"])}</a><span>/</span><span aria-current="page">{e(dict((s, c.t(l)) for s, l in UI["nav"])[c.slug])}</span></nav>'
    return f"""<section class="phero">
  <img src="{c.a(img)}" alt="" style="object-position:{pos}" fetchpriority="high">
  <div class="wrap">{crumbs}<h1 class="serif">{h1}</h1><p>{sub}</p></div>
</section>
"""

def shead(h2, small=""):
    return f'<div class="shead"><h2 class="serif">{h2}</h2><hr><small>{small}</small></div>'

def faq_block(c):
    items = FAQ[c.slug]
    det = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q[c.lang][0])}</summary><p>{e(q[c.lang][1])}</p></details>'
                  for i, q in enumerate(items))
    return f"""<section class="block faq" id="faq">
  <div class="wrap">
    <div class="side">
      <h2 class="serif">{c.t(UI['faq_h'])}</h2>
      <p>{c.t(UI['faq_p'])}</p>
      <a class="btn btn-gold" href="{c.wa()}" target="_blank" rel="noopener">{ic('wa')} {c.t(UI['ask_wa'])}</a>
    </div>
    <div>{det}</div>
  </div>
</section>
"""

def faq_ld(c):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q[c.lang][0],
                            "acceptedAnswer": {"@type": "Answer", "text": q[c.lang][1]}} for q in FAQ[c.slug]]}

def biz_ld(c):
    d = {"@context": "https://schema.org", "@type": ["LocalBusiness", "HomeAndConstructionBusiness"],
         "name": BIZ["name_en"], "alternateName": BIZ["name_ml"], "foundingDate": str(BIZ["founded"]),
         "telephone": [p for p, _ in BIZ["phones"]],
         "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": "Chirayinkeezhu",
                     "addressRegion": BIZ["region"], "postalCode": BIZ["pin"], "addressCountry": "IN"},
         "areaServed": {"@type": "AdministrativeArea", "name": "Thiruvananthapuram district"},
         "hasMap": BIZ["maps"], "logo": abs_url("en", "") + "assets/logo-dark.png"}
    if SITE_URL:
        d["url"] = abs_url("en", "")
    return d

def crumb_ld(c):
    name = dict((s, c.t(l)) for s, l in UI["nav"])[c.slug]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": c.t(UI["home"]), "item": abs_url(c.lang, "")},
        {"@type": "ListItem", "position": 2, "name": name, "item": abs_url(c.lang, c.slug)}]}

def cta(c, img="cta-planks.jpg"):
    p1, p2 = BIZ["phones"]
    return f"""<section class="cta">
  <img src="{c.a(img)}" alt="" loading="lazy">
  <div class="wrap">
    <h2 class="serif">{c.t(UI['cta_h'])}</h2>
    <p>{c.t(UI['cta_p'])}</p>
    <div class="ctas">
      <a class="btn btn-gold" href="{c.wa()}" target="_blank" rel="noopener">{ic('wa')} {c.t(UI['chat_wa'])}</a>
      <a class="btn btn-ghost" href="tel:{p1[0]}">{ic('phone')} {c.t(UI['call'])}</a>
    </div>
    <div class="nums">{c.t('Call','വിളിക്കുക:')} <a href="tel:{p1[0]}">{p1[1][4:]}</a> · <a href="tel:{p2[0]}">{p2[1][4:]}</a></div>
  </div>
</section>
"""

def footer(c):
    nav = UI["nav"]
    col = lambda items: "".join(f'<li><a href="{c.href(s)}">{e(c.t(l))}</a></li>' for s, l in items)
    phones = "".join(f'<a class="ph" href="tel:{p}">{ic("phone")}{d}</a>' for p, d in BIZ["phones"])
    return f"""<footer>
  <div class="wrap">
    <div class="fgrid2">
      <div><a href="{c.href('')}" class="brand" style="align-items:flex-start"><img src="{c.a('logo-white.png')}" alt="Wood Land" width="1100" height="481" style="height:52px"><small>{e(c.t(UI['sub']))}</small></a>
        <p class="fdesc">{c.t('Timber, custom timber cutting and solid wood furniture in Mudapuram, Chirayinkeezhu since 1982.','1982 മുതൽ മുടപുരം, ചിറയിൻകീഴിൽ തടി, കസ്റ്റം തടി കട്ടിംഗ്, മരം ഫർണിച്ചർ.')}</p></div>
      <div><h4>{c.t(UI['quick'])}</h4><ul>{col(nav[:4])}</ul></div>
      <div><h4>{c.t(UI['more'])}</h4><ul>{col(nav[4:])}</ul></div>
      <div><h4>{c.t(UI['visit'])}</h4>
        <a class="addr" target="_blank" rel="noopener" href="{BIZ['maps']}">{ic('pin')}{c.t(UI['address'])}</a>
        <a class="dir" target="_blank" rel="noopener" href="{BIZ['maps']}">{c.t(UI['directions'])} ↗</a>
        {phones}
        <a class="ph" href="{c.wa()}" target="_blank" rel="noopener">{ic('wa')}WhatsApp {BIZ['phones'][0][1]}</a>
      </div>
    </div>
    <div class="copy2"><span>© {e(c.t(BIZ['name_en'], BIZ['name_ml']))}, {c.t(UI['since'])}</span><span><a href="{c.href(c.slug,'en')}">English</a> | <a href="{c.href(c.slug,'ml')}" lang="ml">മലയാളം</a></span></div>
  </div>
</footer>
<a class="fab" href="{c.wa()}" target="_blank" rel="noopener" aria-label="{c.t(UI['chat_wa'])}">{ic('wa')}</a>
<div class="mbar">
  <a class="wa" href="{c.wa()}" target="_blank" rel="noopener">{ic('wa')}{c.t(UI['whatsapp'])}</a>
  <a class="call" href="tel:{BIZ['phones'][0][0]}">{ic('phone')}{c.t(UI['call'])}</a>
</div>
<script src="{c.a('site.js')}" defer></script>
<script src="{c.a('woodland-loader.js')}" defer></script>
</body>
</html>
"""

def areas_strip(c):
    chips = "".join(f"<span>{e(a)}</span>" for a in BIZ["areas_" + c.lang][:5])
    return f"""<section class="areas">
  <div class="wrap">
    <h3 class="serif">{ic('pin')}{c.t(UI['delivery_h'])}</h3>
    <p><b>{c.t(UI['delivery_line'])}</b> {c.t(UI['delivery_confirm'])}</p>
    <div class="chips">{chips}</div>
  </div>
</section>
"""

def why_band(c):
    it = [("cal", c.t("Since 1982", "1982 മുതൽ"), c.t("A legacy of trust and reliability", "വിശ്വാസത്തിന്റെ പാരമ്പര്യം")),
          ("layers", c.t("Quality Timber", "ഗുണമേന്മയുള്ള തടി"), c.t("Timber for building and furniture work", "നിർമ്മാണത്തിനും ഫർണിച്ചറിനും")),
          ("saw", c.t("Custom Cutting", "കസ്റ്റം കട്ടിംഗ്"), c.t("Cut to the sizes you need", "നിങ്ങൾക്ക് വേണ്ട അളവിൽ")),
          ("chair", c.t("Furniture", "ഫർണിച്ചർ"), c.t("Beds, dining sets, chairs and wardrobes", "കട്ടിൽ, ഡൈനിംഗ്, കസേര, അലമാര")),
          ("truck", c.t("Delivery", "ഡെലിവറി"), c.t("Throughout Thiruvananthapuram district", "തിരുവനന്തപുരം ജില്ലയിലുടനീളം"))]
    items = "".join(f'<div class="it">{ic(i)}<b>{h}</b><span>{s}</span></div>' for i, h, s in it)
    return f'<section class="why"><div class="wrap"><h2 class="serif">{c.t("Why Woodland","എന്തുകൊണ്ട് വുഡ്‌ലാൻഡ്")}</h2>{items}</div></section>\n'

# ---------------------------------------------------------------- pages
def timber_cards(c, link_cut=True):
    cards = [("timber-teak.jpg", c.t("Teak Wood", "തേക്ക്"), c.t("Teak timber planks", "തേക്ക് തടി")),
             ("timber-anjili.jpg", c.t("Anjili Wood", "ആഞ്ഞിലി"), c.t("Anjili timber planks", "ആഞ്ഞിലി തടി")),
             ("timber-mahogany.jpg", c.t("Mahogany Wood", "മഹാഗണി"), c.t("Mahogany timber", "മഹാഗണി തടി"))]
    out = "".join(f'<a class="tcard" href="{c.href("timber")}#species"><img src="{c.a(i)}" alt="{alt}" loading="lazy"><h3 class="serif">{n}</h3><span class="arr">{ic("arrow")}</span></a>' for i, n, alt in cards)
    out += (f'<a class="tcard cut" href="{c.href("timber")}#cutting">{ic("saw","ico")}<h3 class="serif">{c.t("Custom Timber Cutting","കസ്റ്റം തടി കട്ടിംഗ്")}</h3>'
            f'<p>{c.t("Send your sizes and use. We cut to your measurements.","അളവുകളും ഉപയോഗവും അയയ്ക്കൂ. നിങ്ങളുടെ അളവിൽ മുറിച്ചു തരും.")}</p><span class="link">{c.t(UI["enquire"])} {ic("arrow")}</span></a>')
    return f'<div class="tgrid">{out}</div>'

FURN = [("beds", "furn-bed.jpg", L("Beds", "കട്ടിലുകൾ"), L("Solid wood bed with carved headboard", "കൊത്തുപണിയുള്ള മരം കട്ടിൽ"), "50% 50%", False),
        ("dining", "furn-dining-kerala.jpg", L("Dining Sets", "ഡൈനിംഗ് സെറ്റുകൾ"), L("Wooden dining table with chairs in a Kerala home", "കേരള വീട്ടിലെ മരം ഡൈനിംഗ് ടേബിളും കസേരകളും"), "50% 60%", False),
        ("chairs", "furn-chairs.jpg", L("Chairs", "കസേരകൾ"), L("Pair of wooden chairs", "രണ്ട് മരം കസേരകൾ"), "50% 50%", True),
        ("wardrobes", "furn-wardrobe.jpg", L("Wardrobes", "അലമാരകൾ"), L("Two-door solid wood wardrobe", "രണ്ട് വാതിലുള്ള മരം അലമാര"), "50% 50%", False)]

def furn_cards(c):
    return "".join(f'<a class="fcard" href="{c.href("furniture")}#{k}"><figure{" class=\"white\"" if w else ""}><img src="{c.a(i)}" alt="{c.t(alt)}" loading="lazy" style="object-position:{pos}"></figure><h3 class="serif">{c.t(n)}</h3></a>'
                   for k, i, n, alt, pos, w in FURN)

def home(c):
    p = c.t
    gal = [("sawmill-yard.jpg", p("Logs and sawn timber in a sawmill yard", "സാമിൽ യാർഡിലെ തടികളും പലകകളും")),
           ("tile-machine.jpg", p("Band saw in a sawmill", "സാമിലിലെ ബാൻഡ് സോ")),
           ("tile-yard.jpg", p("Timber stacks in an open-sided shed", "ഷെഡിൽ അടുക്കി വച്ച തടി")),
           ("furn-bed.jpg", p("Solid wood bed", "മരം കട്ടിൽ"))]
    gal_html = "".join(f'<figure><img src="{c.a(i)}" alt="{a}" loading="lazy"></figure>' for i, a in gal)
    return f"""<main id="main">
<section class="hero">
  <img src="{c.a('hero.jpg')}" alt="{p('Timber stacks and a band saw inside a Kerala sawmill','കേരളത്തിലെ ഒരു സാമിലിൽ അടുക്കി വച്ച തടിയും ബാൻഡ് സോയും')}" fetchpriority="high">
  <div class="wrap">
    <span class="badge">{p('EST. 1982 · ' + YEARS + ' YEARS OF TRUST', '1982 മുതൽ · ' + YEARS + ' വർഷത്തെ വിശ്വാസം')}</span>
    <h1 class="serif">{p('Built on Wood.<br>Rooted in <em>Trust.</em>','തടിയിൽ പണിതത്.<br>വിശ്വാസത്തിൽ <em>വേരൂന്നിയത്.</em>')}</h1>
    <p>{p('Quality timber, custom timber cutting and solid wood furniture since 1982.','1982 മുതൽ ഗുണമേന്മയുള്ള തടി, കസ്റ്റം തടി കട്ടിംഗ്, മരം ഫർണിച്ചർ.')}</p>
    <div class="ctas"><a class="btn btn-gold" href="{c.href('timber')}">{c.t(UI['explore_timber'])} {ic('arrow')}</a></div>
    <div class="trust">
      <span>{ic('award')}{p('Trusted since 1982','1982 മുതൽ വിശ്വസ്തർ')}</span>
      <span>{ic('saw')}{p('Custom timber cutting','കസ്റ്റം തടി കട്ടിംഗ്')}</span>
      <span>{ic('truck')}{p('Delivery across Thiruvananthapuram district','തിരുവനന്തപുരം ജില്ലയിലുടനീളം ഡെലിവറി')}</span>
    </div>
  </div>
</section>
<section class="heritage">
  <div class="wrap">
    <div class="ring"><img src="{c.a('ring.jpg')}" alt="" loading="lazy"></div>
    <div class="big"><strong>{YEARS[:-1]}<sup>+</sup></strong><span>{p('Years of<br>Experience','വർഷത്തെ<br>പരിചയം')}</span></div>
    <div class="txt">{p('Woodland Sawmills &amp; Furniture is a trusted timber and furniture business in Mudapuram, Chirayinkeezhu, Thiruvananthapuram, serving customers since 1982.','1982 മുതൽ തിരുവനന്തപുരം ചിറയിൻകീഴ് മുടപുരത്ത് ഉപഭോക്താക്കളെ സേവിക്കുന്ന വിശ്വസ്ത തടി, ഫർണിച്ചർ സ്ഥാപനമാണ് വുഡ്‌ലാൻഡ് സാമിൽ &amp; ഫർണിച്ചർ.')}<br><a class="link" href="{c.href('about')}">{c.t(UI['read_story'])} {ic('arrow')}</a></div>
  </div>
</section>
<section class="block"><div class="wrap">{shead(p('Our Timber Collection','ഞങ്ങളുടെ തടി ശേഖരം'), p('QUALITY WOOD FOR EVERY NEED','എല്ലാ ആവശ്യത്തിനും നല്ല തടി'))}{timber_cards(c)}
  <p class="note">{p('Species shown are examples. Ask for current stock before visiting.','കാണിച്ചിരിക്കുന്നവ ഉദാഹരണങ്ങൾ മാത്രം. വരുന്നതിന് മുമ്പ് ഇപ്പോഴത്തെ സ്റ്റോക്ക് ചോദിക്കൂ.')}</p></div></section>
<section class="furn">
  <div class="copy">
    <h2 class="serif">{p('Furniture for<br><em>Every Space</em>','എല്ലാ ഇടത്തിനും<br><em>ഫർണിച്ചർ</em>')}</h2>
    <p>{p('Solid wood furniture that brings durability, beauty and warmth to your home. Ask us about current designs and availability.','വീടിന് ഈടും ഭംഗിയും നൽകുന്ന മരം ഫർണിച്ചർ. ഇപ്പോഴത്തെ ഡിസൈനുകളും ലഭ്യതയും ചോദിക്കൂ.')}</p>
    <a class="btn btn-gold" href="{c.href('furniture')}">{c.t(UI['explore_furniture'])} {ic('arrow')}</a>
  </div>
  <div class="fgrid">{furn_cards(c)}</div>
</section>
{why_band(c)}
<section class="block"><div class="wrap">{shead(p('A Glimpse of Our Work','ഞങ്ങളുടെ ജോലികളിൽ നിന്ന്'), p('SAWMILL · TIMBER · FURNITURE','സാമിൽ · തടി · ഫർണിച്ചർ'))}
  <div class="ggrid">{gal_html}</div><p class="note">{c.t(UI['sample_note'])} <a class="link" href="{c.href('gallery')}">{p('View gallery','ഗാലറി കാണുക')} {ic('arrow')}</a></p></div></section>
<section class="pg-teaser"><div class="wrap">
  <div><small>{p('WOOD PRICE GUIDE','തടി വില ഗൈഡ്')}</small><h2 class="serif">{p("Need today's timber price?","ഇന്നത്തെ തടി വില അറിയണോ?")}</h2>
  <p>{p('Learn how timber is measured in cubic feet (CFT), use our calculator, and ask for a current quote.','തടി ക്യൂബിക് അടിയിൽ (CFT) അളക്കുന്നത് മനസ്സിലാക്കൂ, കാൽക്കുലേറ്റർ ഉപയോഗിക്കൂ, ഇന്നത്തെ വില ചോദിക്കൂ.')}</p></div>
  <div class="pg-act"><a class="btn btn-gold" href="{c.href('wood-price-guide')}">{p('Open Price Guide','വില ഗൈഡ് തുറക്കുക')} {ic('arrow')}</a><span class="formula">L × W × T ÷ 1728 = CFT</span></div>
</div></section>
{areas_strip(c)}
{faq_block(c)}
{cta(c)}
</main>
"""

def about(c):
    p = c.t
    vals = [("layers", p("Quality", "ഗുണമേന്മ"), p("Timber chosen and processed with care for the job it will do.", "ഉപയോഗത്തിന് അനുയോജ്യമായ തടി, ശ്രദ്ധയോടെ തയ്യാറാക്കുന്നു.")),
            ("saw", p("Craftsmanship", "കരവിരുത്"), p("Cutting and finishing done by people who know timber.", "തടി അറിയുന്നവരുടെ കട്ടിംഗും ഫിനിഷിംഗും.")),
            ("award", p("Customer Trust", "ഉപഭോക്തൃ വിശ്വാസം"), p("Clear answers on stock, price and delivery before you order.", "ഓർഡറിന് മുമ്പ് സ്റ്റോക്ക്, വില, ഡെലിവറി എന്നിവയിൽ വ്യക്തമായ മറുപടി."))]
    vals_html = "".join(f'<div class="vcard">{ic(i)}<h3 class="serif">{h}</h3><p>{t}</p></div>' for i, h, t in vals)
    what = [("timber", "timber-teak.jpg", p("Timber", "തടി"), p("Timber for doors, windows, furniture making and building work.", "വാതിൽ, ജനൽ, ഫർണിച്ചർ, നിർമ്മാണ ജോലികൾക്കുള്ള തടി.")),
            ("timber", "tile-machine.jpg", p("Custom Timber Cutting", "കസ്റ്റം തടി കട്ടിംഗ്"), p("Timber cut to the sizes you need.", "നിങ്ങൾക്ക് വേണ്ട അളവിൽ തടി മുറിച്ചു നൽകുന്നു.")),
            ("furniture", "furn-dining-kerala.jpg", p("Furniture", "ഫർണിച്ചർ"), p("Beds, dining sets, chairs and wardrobes.", "കട്ടിലുകൾ, ഡൈനിംഗ് സെറ്റുകൾ, കസേരകൾ, അലമാരകൾ."))]
    what_html = "".join(f'<a class="wcard" href="{c.href(s)}"><img src="{c.a(i)}" alt="" loading="lazy"><div><h3 class="serif">{h}</h3><p>{t}</p><span class="link">{p("Learn more","കൂടുതൽ അറിയാം")} {ic("arrow")}</span></div></a>' for s, i, h, t in what)
    return f"""<main id="main">
{page_hero(c, p('About Woodland','ഞങ്ങളെക്കുറിച്ച്'), p('A timber and furniture business in Mudapuram, Chirayinkeezhu, since 1982.','1982 മുതൽ മുടപുരം, ചിറയിൻകീഴിലെ തടി, ഫർണിച്ചർ സ്ഥാപനം.'), 'sawmill-yard.jpg', '40% 50%')}
<section class="block"><div class="wrap split">
  <div>
    <small class="eyebrow">{p('OUR STORY','ഞങ്ങളുടെ കഥ')}</small>
    <h2 class="serif">{p(YEARS + ' years of working with wood', YEARS + ' വർഷമായി തടിയോടൊപ്പം')}</h2>
    <p>{p('Woodland Sawmills &amp; Furniture was established in 1982 at Mudapuram, Chirayinkeezhu in Thiruvananthapuram district. For more than four decades, customers have come to us for timber, for timber cut to size, and for solid wood furniture for their homes.','1982-ൽ തിരുവനന്തപുരം ജില്ലയിലെ ചിറയിൻകീഴ് മുടപുരത്താണ് വുഡ്‌ലാൻഡ് സാമിൽ &amp; ഫർണിച്ചർ ആരംഭിച്ചത്. നാല് പതിറ്റാണ്ടിലേറെയായി തടിക്കും, അളവിൽ മുറിച്ച തടിക്കും, വീട്ടിലേക്കുള്ള മരം ഫർണിച്ചറിനും ആളുകൾ ഞങ്ങളെ തേടിയെത്തുന്നു.')}</p>
    <p>{p('We keep things simple: tell us what you need, and we will tell you honestly what is in stock, what it will cost, and how we can deliver it anywhere in Thiruvananthapuram district.','നിങ്ങൾക്ക് എന്താണ് വേണ്ടതെന്ന് പറയൂ; സ്റ്റോക്കിൽ എന്തുണ്ട്, എത്ര ചിലവാകും, ജില്ലയിൽ എവിടെയും എങ്ങനെ എത്തിക്കാം എന്നെല്ലാം സത്യസന്ധമായി പറഞ്ഞുതരും.')}</p>
    <p class="todo">{p('Owner to supply: founder story, milestones and real photos of the premises and team.','ഉടമ നൽകേണ്ടത്: സ്ഥാപകന്റെ കഥ, പ്രധാന നാഴികക്കല്ലുകൾ, സ്ഥാപനത്തിന്റെയും ടീമിന്റെയും യഥാർത്ഥ ഫോട്ടോകൾ.')}</p>
  </div>
  <div class="facts">
    <div><strong class="serif">1982</strong><span>{p('Established','സ്ഥാപിതം')}</span></div>
    <div><strong class="serif">{YEARS}</strong><span>{p('Years of experience','വർഷത്തെ പരിചയം')}</span></div>
    <div><strong class="serif">{ic('truck')}</strong><span>{p('Delivery across Thiruvananthapuram district','തിരുവനന്തപുരം ജില്ലയിലുടനീളം ഡെലിവറി')}</span></div>
    <div><strong class="serif">{ic('saw')}</strong><span>{p('Custom timber cutting','കസ്റ്റം തടി കട്ടിംഗ്')}</span></div>
  </div>
</div></section>
<section class="why vals"><div class="wrap"><h2 class="serif">{p('What we stand for','ഞങ്ങളുടെ മൂല്യങ്ങൾ')}</h2><div class="vgrid">{vals_html}</div></div></section>
<section class="block"><div class="wrap">{shead(p('What we do','ഞങ്ങൾ ചെയ്യുന്നത്'), p('TIMBER · CUTTING · FURNITURE','തടി · കട്ടിംഗ് · ഫർണിച്ചർ'))}<div class="wgrid">{what_html}</div></div></section>
{areas_strip(c)}
{faq_block(c)}
{cta(c)}
</main>
"""

def timber(c):
    p = c.t
    species = [("teak", "timber-teak.jpg", p("Teak Wood", "തേക്ക്"), p("Valued for strength and natural golden-brown grain. Often chosen for doors, windows and furniture.", "ബലത്തിനും സ്വർണ്ണ-തവിട്ട് നിറമുള്ള ഗ്രെയിനിനും പ്രശസ്തം. വാതിൽ, ജനൽ, ഫർണിച്ചർ എന്നിവയ്ക്ക് സാധാരണ ഉപയോഗിക്കുന്നു.")),
               ("anjili", "timber-anjili.jpg", p("Anjili Wood", "ആഞ്ഞിലി"), p("A traditional Kerala timber widely used in house construction and furniture.", "വീട് നിർമ്മാണത്തിനും ഫർണിച്ചറിനും വ്യാപകമായി ഉപയോഗിക്കുന്ന പരമ്പരാഗത കേരള തടി.")),
               ("mahogany", "timber-mahogany.jpg", p("Mahogany Wood", "മഹാഗണി"), p("Reddish-brown timber with an even grain, popular for furniture and interior work.", "ഒരേപോലുള്ള ഗ്രെയിനുള്ള ചുവപ്പ്-തവിട്ട് തടി; ഫർണിച്ചറിനും ഇന്റീരിയറിനും പ്രിയം."))]
    sp = "".join(f'<article class="scard" id="{k}"><img src="{c.a(i)}" alt="{n}" loading="lazy"><div><h3 class="serif">{n}</h3><p>{d}</p><span class="pill">{c.t(UI["confirm_stock"])}</span>'
                 f'<a class="link" href="{c.wa(p("Hello Woodland, I would like to know current stock and sizes of ","ഹലോ വുഡ്‌ലാൻഡ്, ഇതിന്റെ ഇപ്പോഴത്തെ സ്റ്റോക്കും അളവുകളും അറിയണം: ") + n)}" target="_blank" rel="noopener">{p("Ask on WhatsApp","വാട്ട്സ്ആപ്പിൽ ചോദിക്കൂ")} {ic("arrow")}</a></div></article>' for k, i, n, d in species)
    steps = [(p("Tell us the timber", "തടി ഇനം പറയൂ"), p("Species, or what the timber is for.", "ഏത് തടി, അല്ലെങ്കിൽ എന്തിനാണ് തടി.")),
             (p("Send the sizes", "അളവുകൾ അയയ്ക്കൂ"), p("Length, width and thickness, and how many pieces.", "നീളം, വീതി, കനം, എത്ര കഷണങ്ങൾ.")),
             (p("We confirm", "ഞങ്ങൾ ഉറപ്പിക്കും"), p("Availability, cutting and a price for your order.", "ലഭ്യത, കട്ടിംഗ്, നിങ്ങളുടെ ഓർഡറിന്റെ വില.")),
             (p("Collect or get it delivered", "എടുക്കാം അല്ലെങ്കിൽ ഡെലിവറി"), p("Anywhere in Thiruvananthapuram district.", "തിരുവനന്തപുരം ജില്ലയിൽ എവിടെയും."))]
    st = "".join(f'<li><b class="serif">0{n+1}</b><h3>{h}</h3><p>{d}</p></li>' for n, (h, d) in enumerate(steps))
    uses = [("door", p("Doors & windows", "വാതിലും ജനലും")), ("chair", p("Furniture making", "ഫർണിച്ചർ നിർമ്മാണം")),
            ("layers", p("Building work", "നിർമ്മാണ ജോലികൾ")), ("saw", p("Custom sizes", "ഇഷ്ടമുള്ള അളവുകൾ"))]
    us = "".join(f'<div>{ic(i)}<span>{t}</span></div>' for i, t in uses)
    return f"""<main id="main">
{page_hero(c, p('Timber &amp; Custom Cutting','തടിയും കസ്റ്റം കട്ടിംഗും'), p('Timber for building and furniture work, cut to the sizes you need.','നിർമ്മാണത്തിനും ഫർണിച്ചറിനുമുള്ള തടി, നിങ്ങൾക്ക് വേണ്ട അളവിൽ മുറിച്ചു തരുന്നു.'), 'hero.jpg', '75% 70%')}
<section class="block"><div class="wrap">
  <div class="intro"><p>{p('Looking for a timber shop near Chirayinkeezhu, Attingal or Varkala? Woodland supplies timber from Mudapuram and cuts it to size. Stock changes through the year, so message us for the species and sizes available today.','ചിറയിൻകീഴ്, ആറ്റിങ്ങൽ, വർക്കല ഭാഗത്ത് തടി കട അന്വേഷിക്കുകയാണോ? മുടപുരത്ത് നിന്ന് വുഡ്‌ലാൻഡ് തടി നൽകുകയും അളവിൽ മുറിച്ചു തരികയും ചെയ്യുന്നു. സ്റ്റോക്ക് മാറിക്കൊണ്ടിരിക്കുന്നതിനാൽ ഇന്ന് ലഭ്യമായ ഇനങ്ങളും അളവുകളും അറിയാൻ സന്ദേശം അയയ്ക്കൂ.')}</p>
  <div class="uses">{us}</div></div>
</div></section>
<section class="block alt" id="species"><div class="wrap">{shead(p('Timber species','തടി ഇനങ്ങൾ'), p('CONFIRM CURRENT STOCK','സ്റ്റോക്ക് ഉറപ്പിക്കുക'))}<div class="sgrid">{sp}</div>
  <p class="note">{p('Species and photos are shown as examples until Woodland confirms current stock.','വുഡ്‌ലാൻഡ് സ്റ്റോക്ക് ഉറപ്പിക്കുന്നതുവരെ ഇനങ്ങളും ചിത്രങ്ങളും ഉദാഹരണങ്ങൾ മാത്രം.')}</p></div></section>
<section class="cutting" id="cutting"><div class="wrap split">
  <div><small class="eyebrow light">{p('CUSTOM TIMBER CUTTING','കസ്റ്റം തടി കട്ടിംഗ്')}</small><h2 class="serif">{p('Cut to your measurements','നിങ്ങളുടെ അളവിൽ മുറിച്ചു തരും')}</h2>
  <p>{p('Need beams, planks or frames in a particular size? Send your measurements and what the timber is for. We will confirm whether it can be cut from the timber available.','പ്രത്യേക അളവിൽ ബീമുകളോ പലകകളോ ഫ്രെയിമുകളോ വേണോ? അളവുകളും ഉപയോഗവും അയയ്ക്കൂ. ലഭ്യമായ തടിയിൽ നിന്ന് മുറിക്കാനാകുമോ എന്ന് ഉറപ്പിച്ചു പറയും.')}</p>
  <a class="btn btn-gold" href="{c.wa(p('Hello Woodland, I need timber cut to size. Species: , Sizes (L x W x T): , Quantity: , Location: ','ഹലോ വുഡ്‌ലാൻഡ്, അളവിൽ മുറിച്ച തടി വേണം. ഇനം: , അളവുകൾ (നീ x വീ x ക): , എണ്ണം: , സ്ഥലം: '))}" target="_blank" rel="noopener">{ic('wa')} {p('Send my sizes','അളവുകൾ അയയ്ക്കാം')}</a></div>
  <ol class="steps">{st}</ol>
</div></section>
<section class="block"><div class="wrap cft-mini">
  <div><h2 class="serif">{p('How is timber measured?','തടി എങ്ങനെ അളക്കുന്നു?')}</h2><p>{p('Timber is usually sold by the cubic foot (CFT). For a piece measured in inches: <b>length × width × thickness ÷ 1,728</b>.','തടി സാധാരണ ക്യൂബിക് അടി (CFT) കണക്കിലാണ് വിൽക്കുന്നത്. ഇഞ്ചിൽ അളന്നാൽ: <b>നീളം × വീതി × കനം ÷ 1,728</b>.')}</p></div>
  <a class="btn btn-dark" href="{c.href('wood-price-guide')}#calculator">{p('Open CFT calculator','CFT കാൽക്കുലേറ്റർ')} {ic('arrow')}</a>
</div></section>
{areas_strip(c)}
{faq_block(c)}
{cta(c)}
</main>
"""

def furniture(c):
    p = c.t
    desc = {"beds": p("Solid wood beds with a sturdy frame and a classic headboard. Ask about the sizes and finishes available now.", "ഉറപ്പുള്ള ഫ്രെയിമും ക്ലാസിക് ഹെഡ്‌ബോർഡുമുള്ള മരം കട്ടിലുകൾ. ഇപ്പോൾ ലഭ്യമായ അളവുകളും ഫിനിഷുകളും ചോദിക്കൂ."),
            "dining": p("Dining tables with matching chairs for family meals. Tell us how many seats you need.", "കുടുംബത്തിന് ഒരുമിച്ച് ഇരിക്കാൻ ഡൈനിംഗ് ടേബിളും കസേരകളും. എത്ര സീറ്റ് വേണമെന്ന് പറയൂ."),
            "chairs": p("Wooden chairs for dining, living rooms and verandas.", "ഡൈനിംഗിനും സ്വീകരണമുറിക്കും വരാന്തയ്ക്കുമുള്ള മരം കസേരകൾ."),
            "wardrobes": p("Wooden wardrobes with generous storage. Confirm sizes, finish and stock with us.", "ധാരാളം സ്ഥലമുള്ള മരം അലമാരകൾ. അളവും ഫിനിഷും സ്റ്റോക്കും ഉറപ്പിക്കൂ.")}
    rows = ""
    for n, (k, i, name, alt, pos, w) in enumerate(FURN):
        nm = c.t(name)
        rows += (f'<article class="frow{" rev" if n % 2 else ""}" id="{k}"><figure{" class=\"white\"" if w else ""}><img src="{c.a(i)}" alt="{c.t(alt)}" loading="lazy" style="object-position:{pos}"></figure>'
                 f'<div><small class="eyebrow">0{n+1}</small><h2 class="serif">{nm}</h2><p>{desc[k]}</p>'
                 f'<a class="btn btn-gold" href="{c.wa(p("Hello Woodland, I would like to know about your ","ഹലോ വുഡ്‌ലാൻഡ്, ഇതിനെക്കുറിച്ച് അറിയണം: ") + nm)}" target="_blank" rel="noopener">{ic("wa")} {p("Ask about","ചോദിക്കൂ:")} {nm}</a></div></article>')
    return f"""<main id="main">
{page_hero(c, p('Wooden Furniture','മരം ഫർണിച്ചർ'), p('Beds, dining sets, chairs and wardrobes for your home.','വീട്ടിലേക്ക് കട്ടിലുകൾ, ഡൈനിംഗ് സെറ്റുകൾ, കസേരകൾ, അലമാരകൾ.'), 'furn-dining-kerala.jpg', '50% 55%')}
<section class="block"><div class="wrap"><div class="intro"><p>{p('Visit Woodland in Chirayinkeezhu for solid wood furniture, or message us first to see current designs. We deliver throughout Thiruvananthapuram district, including Attingal and Varkala.','മരം ഫർണിച്ചറിന് ചിറയിൻകീഴ് വുഡ്‌ലാൻഡ് സന്ദർശിക്കൂ, അല്ലെങ്കിൽ ഇപ്പോഴത്തെ ഡിസൈനുകൾ കാണാൻ ആദ്യം സന്ദേശം അയയ്ക്കൂ. ആറ്റിങ്ങൽ, വർക്കല ഉൾപ്പെടെ തിരുവനന്തപുരം ജില്ലയിലുടനീളം ഡെലിവറി ചെയ്യുന്നു.')}</p></div>
<div class="fnav">{''.join(f'<a href="#{k}">{c.t(nm)}</a>' for k, _, nm, *_ in FURN)}</div>
{rows}
<div class="refbox">{ic('camera')}<div><h3 class="serif">{p('Have a design in mind?','മനസ്സിൽ ഒരു ഡിസൈൻ ഉണ്ടോ?')}</h3><p>{p('Send a reference photo with your size requirements. We will confirm whether it can be supplied.','അളവുകൾ സഹിതം ഒരു റഫറൻസ് ഫോട്ടോ അയയ്ക്കൂ. ലഭ്യമാക്കാനാകുമോ എന്ന് ഉറപ്പിച്ചു പറയും.')}</p></div><a class="btn btn-gold" href="{c.wa(p('Hello Woodland, I have a furniture design in mind. I will send a reference photo.','ഹലോ വുഡ്‌ലാൻഡ്, എനിക്ക് ഒരു ഫർണിച്ചർ ഡിസൈൻ ഉണ്ട്. റഫറൻസ് ഫോട്ടോ അയയ്ക്കാം.'))}" target="_blank" rel="noopener">{ic('wa')} {p('Send photo','ഫോട്ടോ അയയ്ക്കൂ')}</a></div>
<p class="note">{c.t(UI['sample_note'])}</p>
</div></section>
{areas_strip(c)}
{faq_block(c)}
{cta(c)}
</main>
"""

def price_guide(c):
    p = c.t
    factors = [("layers", p("Species", "തടി ഇനം"), p("Teak, Anjili and Mahogany are priced differently.", "തേക്ക്, ആഞ്ഞിലി, മഹാഗണി എന്നിവയ്ക്ക് വ്യത്യസ്ത വില.")),
               ("ruler", p("Size", "അളവ്"), p("Longer and wider pieces usually cost more per CFT.", "നീളവും വീതിയും കൂടിയ കഷണങ്ങൾക്ക് CFT-ക്ക് വില കൂടാം.")),
               ("award", p("Quality & grade", "ഗുണമേന്മ"), p("Straight grain and fewer knots raise the value.", "നേരായ ഗ്രെയിനും കുറഞ്ഞ കെട്ടുകളും വില കൂട്ടും.")),
               ("drop", p("Moisture", "ഈർപ്പം"), p("Seasoned (dried) timber is priced differently from fresh-cut.", "ഉണങ്ങിയ തടിക്കും പുതിയ തടിക്കും വില വ്യത്യാസമുണ്ട്.")),
               ("saw", p("Cutting & processing", "കട്ടിംഗ്"), p("Custom cutting can change the quote.", "കസ്റ്റം കട്ടിംഗ് വിലയിൽ മാറ്റം വരുത്താം.")),
               ("truck", p("Availability & delivery", "ലഭ്യതയും ഡെലിവറിയും"), p("Market supply and your location affect the total.", "വിപണിയിലെ ലഭ്യതയും നിങ്ങളുടെ സ്ഥലവും ആകെ വിലയെ ബാധിക്കും."))]
    fc = "".join(f'<div class="factor">{ic(i)}<h3>{h}</h3><p>{t}</p></div>' for i, h, t in factors)
    return f"""<main id="main">
{page_hero(c, p('Wood Price Guide','തടി വില ഗൈഡ്'), p('How timber is priced in Kerala, how to calculate CFT, and how to get today’s price.','കേരളത്തിൽ തടി വില എങ്ങനെ, CFT എങ്ങനെ കണക്കാക്കാം, ഇന്നത്തെ വില എങ്ങനെ അറിയാം.'), 'planks-wide.jpg', '50% 50%')}
<section class="block"><div class="wrap split">
  <div><small class="eyebrow">{p('THE SHORT ANSWER','ചുരുക്കത്തിൽ')}</small>
  <h2 class="serif">{p("Why we don't publish a fixed price list","എന്തുകൊണ്ട് നിശ്ചിത വിലപ്പട്ടിക ഇല്ല")}</h2>
  <p>{p('Timber prices in Kerala change with species, size, quality and supply, sometimes week to week. A price you find online without a date can be out of date. The reliable way to know today’s rate for teak, anjili or mahogany is to ask with your sizes and quantity.','കേരളത്തിൽ തടി വില ഇനം, അളവ്, ഗുണമേന്മ, ലഭ്യത എന്നിവ അനുസരിച്ച് ചിലപ്പോൾ ആഴ്ചതോറും മാറും. തീയതിയില്ലാതെ ഓൺലൈനിൽ കാണുന്ന വില പഴയതാകാം. തേക്ക്, ആഞ്ഞിലി, മഹാഗണി എന്നിവയുടെ ഇന്നത്തെ വില അറിയാൻ അളവും എണ്ണവും സഹിതം ചോദിക്കുന്നതാണ് ഉറപ്പുള്ള വഴി.')}</p>
  <a class="btn btn-gold" href="{c.wa(p("Hello Woodland, please share today's timber price. Species: , Sizes: , Quantity: ","ഹലോ വുഡ്‌ലാൻഡ്, ഇന്നത്തെ തടി വില അറിയിക്കാമോ? ഇനം: , അളവുകൾ: , എണ്ണം: "))}" target="_blank" rel="noopener">{ic('wa')} {p("Ask for today's price","ഇന്നത്തെ വില ചോദിക്കൂ")}</a></div>
  <div class="pricebox"><small>{p('PRICE LIST','വിലപ്പട്ടിക')}</small><p class="serif">{p('Current rates are shared on request, dated and confirmed by Woodland.','ഇപ്പോഴത്തെ വില ആവശ്യപ്പെടുമ്പോൾ, തീയതി സഹിതം വുഡ്‌ലാൻഡ് ഉറപ്പിച്ചു നൽകും.')}</p><span>{p('Owner can add a dated rate table here later.','തീയതിയുള്ള വിലപ്പട്ടിക പിന്നീട് ഇവിടെ ചേർക്കാം.')}</span></div>
</div></section>
<section class="block alt"><div class="wrap">{shead(p('What affects the price','വിലയെ ബാധിക്കുന്നവ'), p('6 FACTORS','6 കാര്യങ്ങൾ'))}<div class="fgrid3">{fc}</div></div></section>
<section class="block" id="calculator"><div class="wrap split calc-wrap">
  <div><small class="eyebrow">{p('CFT CALCULATOR','CFT കാൽക്കുലേറ്റർ')}</small><h2 class="serif">{p('How much is 1 CFT of wood?','1 CFT തടി എത്രയാണ്?')}</h2>
    <p>{p('One cubic foot is a block 12 × 12 × 12 inches. For any rectangular piece:','ഒരു ക്യൂബിക് അടി = 12 × 12 × 12 ഇഞ്ച്. ഏത് ചതുര കഷണത്തിനും:')}</p>
    <div class="formula big">{p('Length (in) × Width (in) × Thickness (in) ÷ 1,728','നീളം (ഇഞ്ച്) × വീതി (ഇഞ്ച്) × കനം (ഇഞ്ച്) ÷ 1,728')}</div>
    <p>{p('If length is in feet: <b>Length (ft) × Width (in) × Thickness (in) ÷ 144</b>.','നീളം അടിയിലാണെങ്കിൽ: <b>നീളം (അടി) × വീതി (ഇഞ്ച്) × കനം (ഇഞ്ച്) ÷ 144</b>.')}</p>
    <p class="example"><b>{p('Example','ഉദാഹരണം')}:</b> {p('a 6 ft piece, 6 in wide and 4 in thick = 72 × 6 × 4 ÷ 1,728 = <b>1 CFT</b>.','6 അടി നീളം, 6 ഇഞ്ച് വീതി, 4 ഇഞ്ച് കനം = 72 × 6 × 4 ÷ 1,728 = <b>1 CFT</b>.')}</p>
  </div>
  <form class="calc" id="cft" data-lang="{c.lang}" data-wa="{BIZ['wa']}">
    <div class="row"><label>{p('Length','നീളം')}<input type="number" name="l" min="0" step="any" value="6" inputmode="decimal"></label>
      <label>{p('Unit','യൂണിറ്റ്')}<select name="lu"><option value="ft">{p('feet','അടി')}</option><option value="in">{p('inches','ഇഞ്ച്')}</option></select></label></div>
    <div class="row"><label>{p('Width (inches)','വീതി (ഇഞ്ച്)')}<input type="number" name="w" min="0" step="any" value="6" inputmode="decimal"></label>
      <label>{p('Thickness (inches)','കനം (ഇഞ്ച്)')}<input type="number" name="t" min="0" step="any" value="4" inputmode="decimal"></label></div>
    <label>{p('Number of pieces','കഷണങ്ങളുടെ എണ്ണം')}<input type="number" name="n" min="1" step="1" value="1" inputmode="numeric"></label>
    <output class="result" aria-live="polite"><span>{p('Total volume','ആകെ അളവ്')}</span><strong id="cft-out">1.000 CFT</strong></output>
    <p class="disc">{p('Estimate only. Woodland will confirm the measurement method and the price.','ഏകദേശ കണക്ക് മാത്രം. അളക്കുന്ന രീതിയും വിലയും വുഡ്‌ലാൻഡ് ഉറപ്പിക്കും.')}</p>
    <a class="btn btn-gold wide" id="cft-wa" href="#" target="_blank" rel="noopener">{ic('wa')} {p('Send to Woodland for a quote','വിലയ്ക്കായി വുഡ്‌ലാൻഡിന് അയയ്ക്കൂ')}</a>
  </form>
</div></section>
{faq_block(c)}
{cta(c)}
</main>
"""

GALLERY = [("sawmill-yard.jpg", "sawmill", L("Logs and sawn timber in a sawmill yard", "സാമിൽ യാർഡിലെ തടികൾ")),
           ("tile-machine.jpg", "sawmill", L("Band saw in a sawmill", "സാമിലിലെ ബാൻഡ് സോ")),
           ("hero.jpg", "sawmill", L("Inside a Kerala sawmill", "ഒരു കേരള സാമിലിനുള്ളിൽ")),
           ("timber-teak.jpg", "timber", L("Stacked teak timber", "അടുക്കി വച്ച തേക്ക് തടി")),
           ("tile-yard.jpg", "timber", L("Timber stacks in an open shed", "ഷെഡിലെ തടി കൂമ്പാരം")),
           ("timber-mahogany.jpg", "timber", L("Mahogany planks", "മഹാഗണി പലകകൾ")),
           ("planks-wide.jpg", "timber", L("Freshly sawn planks", "പുതുതായി മുറിച്ച പലകകൾ")),
           ("timber-anjili.jpg", "timber", L("Anjili planks", "ആഞ്ഞിലി പലകകൾ")),
           ("furn-bed.jpg", "furniture", L("Solid wood bed", "മരം കട്ടിൽ")),
           ("furn-dining-kerala.jpg", "furniture", L("Dining set in a Kerala home", "കേരള വീട്ടിലെ ഡൈനിംഗ് സെറ്റ്")),
           ("furn-wardrobe.jpg", "furniture", L("Wooden wardrobe", "മരം അലമാര")),
           ("furn-dining-studio.jpg", "furniture", L("Dining table with six chairs", "ആറ് കസേരയുള്ള ഡൈനിംഗ് ടേബിൾ")),
           ("furn-chairs.jpg", "furniture", L("Wooden chairs", "മരം കസേരകൾ"))]

def gallery(c):
    p = c.t
    cats = [("all", p("All", "എല്ലാം")), ("sawmill", p("Sawmill", "സാമിൽ")), ("timber", p("Timber", "തടി")),
            ("furniture", p("Furniture", "ഫർണിച്ചർ")), ("premises", p("Premises", "സ്ഥാപനം"))]
    btns = "".join(f'<button type="button" data-f="{k}"{" class=\"on\" aria-pressed=\"true\"" if k=="all" else " aria-pressed=\"false\""}>{n}</button>' for k, n in cats)
    items = "".join(f'<figure class="gi" data-c="{cat}"><button type="button" data-full="{c.a(i)}" aria-label="{c.t(a)}"><img src="{c.a(i)}" alt="{c.t(a)}" loading="lazy"></button><figcaption>{c.t(a)}<span class="tag">{p("Sample","സാമ്പിൾ")}</span></figcaption></figure>' for i, cat, a in GALLERY)
    return f"""<main id="main">
{page_hero(c, p('Gallery','ഗാലറി'), p('Timber, sawmill work and furniture.','തടി, സാമിൽ ജോലികൾ, ഫർണിച്ചർ.'), 'sawmill-yard.jpg', '50% 45%')}
<section class="block"><div class="wrap">
  <div class="filters" role="group" aria-label="{p('Filter photos','ചിത്രങ്ങൾ തിരഞ്ഞെടുക്കുക')}">{btns}</div>
  <div class="gal" id="gal">{items}
    <div class="gempty" data-c="premises">{ic('camera')}<h3 class="serif">{p('Premises photos coming soon','സ്ഥാപനത്തിന്റെ ചിത്രങ്ങൾ ഉടൻ')}</h3><p>{p('Real photos of the Woodland yard and showroom will be added here.','വുഡ്‌ലാൻഡ് യാർഡിന്റെയും ഷോറൂമിന്റെയും യഥാർത്ഥ ചിത്രങ്ങൾ ഇവിടെ ചേർക്കും.')}</p></div>
  </div>
  <p class="note">{c.t(UI['sample_note'])}</p>
</div></section>
<dialog class="lightbox" id="lb"><button type="button" class="lb-x" aria-label="{p('Close','അടയ്ക്കുക')}">×</button><img alt=""><p></p></dialog>
{faq_block(c)}
{cta(c)}
</main>
"""

def delivery(c):
    p = c.t
    chips = "".join(f"<li>{ic('pin')}{e(a)}</li>" for a in BIZ["areas_" + c.lang])
    steps = [(p("Send your location", "ലൊക്കേഷൻ അയയ്ക്കൂ"), p("Your pin code, or share your location on WhatsApp.", "പിൻകോഡ്, അല്ലെങ്കിൽ വാട്ട്സ്ആപ്പിൽ ലൊക്കേഷൻ.")),
             (p("Tell us the order", "ഓർഡർ പറയൂ"), p("Timber or furniture, and the quantity.", "തടിയോ ഫർണിച്ചറോ, എത്ര എണ്ണം.")),
             (p("We confirm", "ഞങ്ങൾ ഉറപ്പിക്കും"), p("Delivery availability and charges for your address.", "നിങ്ങളുടെ വിലാസത്തിലേക്കുള്ള ഡെലിവറിയും ചാർജും.")),
             (p("Delivered", "ഡെലിവറി"), p("To your home or construction site.", "വീട്ടിലേക്കോ നിർമ്മാണ സൈറ്റിലേക്കോ."))]
    st = "".join(f'<li><b class="serif">0{n+1}</b><h3>{h}</h3><p>{d}</p></li>' for n, (h, d) in enumerate(steps))
    return f"""<main id="main">
{page_hero(c, p('Delivery Areas','ഡെലിവറി ഏരിയകൾ'), p('Timber and furniture delivered throughout Thiruvananthapuram district.','തിരുവനന്തപുരം ജില്ലയിലുടനീളം തടിയും ഫർണിച്ചറും ഡെലിവറി.'), 'hero.jpg', '35% 60%')}
<section class="block"><div class="wrap split">
  <div><small class="eyebrow">{p('WHERE WE DELIVER','ഡെലിവറി എവിടെയെല്ലാം')}</small>
  <h2 class="serif">{p('Throughout Thiruvananthapuram district','തിരുവനന്തപുരം ജില്ലയിലുടനീളം')}</h2>
  <p>{p('From our yard in Mudapuram, Chirayinkeezhu, we deliver timber and furniture across Thiruvananthapuram district, including areas such as:','മുടപുരം, ചിറയിൻകീഴിലെ ഞങ്ങളുടെ യാർഡിൽ നിന്ന് തിരുവനന്തപുരം ജില്ലയിലുടനീളം തടിയും ഫർണിച്ചറും ഡെലിവറി ചെയ്യുന്നു, ഉദാഹരണത്തിന്:')}</p>
  <ul class="arealist">{chips}</ul>
  <p class="note">{p('Delivery to every address and the charge are confirmed for your exact location before you order.','ഓരോ വിലാസത്തിലേക്കുമുള്ള ഡെലിവറിയും ചാർജും ഓർഡറിന് മുമ്പ് ഉറപ്പിക്കും.')}</p>
  <a class="btn btn-gold" href="{c.wa(p('Hello Woodland, do you deliver to my location? Pin code: ','ഹലോ വുഡ്‌ലാൻഡ്, എന്റെ സ്ഥലത്തേക്ക് ഡെലിവറി ഉണ്ടോ? പിൻകോഡ്: '))}" target="_blank" rel="noopener">{ic('wa')} {p('Check my area','എന്റെ സ്ഥലം പരിശോധിക്കൂ')}</a></div>
  <div class="districtcard"><div class="dc-pin">{ic('pin')}</div><h3 class="serif">{p('Woodland, Mudapuram','വുഡ്‌ലാൻഡ്, മുടപുരം')}</h3><p>{c.t(UI['address'])}</p>
    <a class="btn btn-dark" href="{BIZ['maps']}" target="_blank" rel="noopener">{c.t(UI['directions'])} ↗</a></div>
</div></section>
<section class="cutting"><div class="wrap">
  <h2 class="serif center">{p('How delivery works','ഡെലിവറി എങ്ങനെ')}</h2><ol class="steps row4">{st}</ol>
</div></section>
{faq_block(c)}
{cta(c)}
</main>
"""

def contact(c):
    p = c.t
    p1, p2 = BIZ["phones"]
    opts = [p("Timber", "തടി"), p("Custom timber cutting", "കസ്റ്റം കട്ടിംഗ്"), p("Furniture", "ഫർണിച്ചർ"), p("Today's price", "ഇന്നത്തെ വില"), p("Delivery", "ഡെലിവറി"), p("Other", "മറ്റുള്ളവ")]
    return f"""<main id="main">
{page_hero(c, p('Contact Woodland','ബന്ധപ്പെടുക'), p('Call, WhatsApp or visit us in Mudapuram, Chirayinkeezhu.','വിളിക്കൂ, വാട്ട്സ്ആപ്പ് ചെയ്യൂ, അല്ലെങ്കിൽ മുടപുരത്ത് സന്ദർശിക്കൂ.'), 'sawmill-yard.jpg', '80% 60%')}
<section class="block"><div class="wrap">
  <div class="ccards">
    <a class="ccard wa" href="{c.wa()}" target="_blank" rel="noopener">{ic('wa')}<small>WhatsApp</small><b>{p1[1]}</b><span>{p('Fastest for enquiries','അന്വേഷണത്തിന് ഏറ്റവും എളുപ്പം')}</span></a>
    <a class="ccard" href="tel:{p1[0]}">{ic('phone')}<small>{p('Call','വിളിക്കുക')}</small><b>{p1[1]}</b><span>{p('Tap to call','വിളിക്കാൻ അമർത്തുക')}</span></a>
    <a class="ccard" href="tel:{p2[0]}">{ic('phone')}<small>{p('Call','വിളിക്കുക')}</small><b>{p2[1]}</b><span>{p('Tap to call','വിളിക്കാൻ അമർത്തുക')}</span></a>
    <a class="ccard" href="{BIZ['maps']}" target="_blank" rel="noopener">{ic('pin')}<small>{p('Visit','സന്ദർശിക്കുക')}</small><b>{p('Mudapuram P.O., Chirayinkeezhu','മുടപുരം പി.ഒ., ചിറയിൻകീഴ്')}</b><span>{c.t(UI['directions'])} ↗</span></a>
  </div>
</div></section>
<section class="block alt"><div class="wrap split">
  <div>
    <small class="eyebrow">{p('SEND AN ENQUIRY','അന്വേഷണം അയയ്ക്കൂ')}</small>
    <h2 class="serif">{p('Tell us what you need','നിങ്ങൾക്ക് എന്താണ് വേണ്ടത്?')}</h2>
    <p>{p('Fill this in and tap Send. It opens WhatsApp with your message ready, so you can add photos before sending.','ഇത് പൂരിപ്പിച്ച് അയയ്ക്കുക അമർത്തൂ. സന്ദേശം തയ്യാറാക്കി വാട്ട്സ്ആപ്പ് തുറക്കും; അയയ്ക്കുന്നതിന് മുമ്പ് ഫോട്ടോകളും ചേർക്കാം.')}</p>
    <div class="addrbox">
      <h3 class="serif">{p('Address','വിലാസം')}</h3>
      <a class="addr dark" href="{BIZ['maps']}" target="_blank" rel="noopener">{ic('pin')}{c.t(UI['address'])}</a>
      <h3 class="serif">{p('Opening hours','പ്രവർത്തന സമയം')}</h3>
      <p>{p('Please call to confirm current opening hours before visiting, especially on Sundays.','സന്ദർശിക്കുന്നതിന് മുമ്പ്, പ്രത്യേകിച്ച് ഞായറാഴ്ച, സമയം വിളിച്ച് ഉറപ്പിക്കുക.')}</p>
    </div>
  </div>
  <form class="eform" id="eform" data-wa="{BIZ['wa']}" data-lang="{c.lang}">
    <label>{p('Your name','പേര്')}<input name="name" required autocomplete="name"></label>
    <label>{p('Phone','ഫോൺ')}<input name="phone" type="tel" autocomplete="tel" inputmode="tel"></label>
    <label>{p('I am asking about','വിഷയം')}<select name="topic">{''.join(f'<option>{o}</option>' for o in opts)}</select></label>
    <label>{p('Location or pin code','സ്ഥലം / പിൻകോഡ്')}<input name="loc"></label>
    <label>{p('Message','സന്ദേശം')}<textarea name="msg" rows="4" placeholder="{p('Species, sizes, quantity, or the furniture you want','ഇനം, അളവുകൾ, എണ്ണം, അല്ലെങ്കിൽ വേണ്ട ഫർണിച്ചർ')}"></textarea></label>
    <button class="btn btn-gold wide" type="submit">{ic('wa')} {p('Send on WhatsApp','വാട്ട്സ്ആപ്പിൽ അയയ്ക്കൂ')}</button>
  </form>
</div></section>
<section class="mapcta"><div class="wrap"><div>{ic('pin')}<div><h2 class="serif">{p('Find us on Google Maps','ഗൂഗിൾ മാപ്പിൽ കാണാം')}</h2><p>{c.t(UI['address'])}</p></div></div>
  <a class="btn btn-gold" href="{BIZ['maps']}" target="_blank" rel="noopener">{c.t(UI['directions'])} ↗</a></div></section>
{faq_block(c)}
</main>
"""

BUILDERS = {"": home, "about": about, "timber": timber, "furniture": furniture, "wood-price-guide": price_guide,
            "gallery": gallery, "delivery-areas": delivery, "contact": contact}

def build():
    # Remove only what this script generates, so a repository folder (.git, README, _source) is kept.
    os.makedirs(OUT, exist_ok=True)
    for name in ["assets", "ml", "robots.txt", "sitemap.xml", "index.html"] + [s for s in BUILDERS if s]:
        path = os.path.join(OUT, name)
        if os.path.isdir(path):
            shutil.rmtree(path)
        elif os.path.exists(path):
            os.remove(path)
    shutil.copytree(ASSET_SRC, os.path.join(OUT, "assets"))
    loader = open(os.path.join(HERE, "loader.html")).read()
    for lang in ("en", "ml"):
        for slug in PAGES:
            c = Ctx(lang, slug)
            title, desc = META[slug][lang]
            ld = [faq_ld(c)]
            if slug in ("", "contact"):
                ld.insert(0, biz_ld(c))
            if slug:
                ld.append(crumb_ld(c))
            if slug == "":
                ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": BIZ["name_en"], "inLanguage": ["en", "ml"]})
            doc = (head(c, title, desc, ld) + loader.replace("{ROOT}", c.root) + ICONS + header(c)
                   + BUILDERS[slug](c) + footer(c))
            d = os.path.join(OUT, "ml" if lang == "ml" else "", slug)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w").write(doc)
    open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\n" + (f"Sitemap: {SITE_URL}/sitemap.xml\n" if SITE_URL else ""))
    if SITE_URL:
        urls = "".join(f"<url><loc>{abs_url(l, s)}</loc></url>" for l in ("en", "ml") for s in PAGES)
        open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    print("built", OUT, "explicit" if EXPLICIT else "")

if __name__ == "__main__":
    build()
