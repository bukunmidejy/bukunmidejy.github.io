"""Builds every page of the Zenvoy website.

Run from the repository root:   python3 tools/build.py
Then commit the changed .html files.

To change a price, a car or a line of text, edit the data near the top of this file and run it again.
"""
import html, json, os, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://bukunmidejy.github.io"
PHONE_INTL = "2348107217858"
PHONE_SHOW = "0810 721 7858"
EMAIL = "hellozenvoy@gmail.com"
INSTAGRAM = "https://www.instagram.com/ridezenvoy/"
TIKTOK = "https://www.tiktok.com/@ridezenvoy"

# ---- cars and prices ------------------------------------------------------
# prices: {hours: naira}. None shows "Ask for price".
# Cards show one "from" price: the lowest-hours price. The booking form shows a price only where one is listed here.
CARS = [
    dict(id="camry-2017", group="everyday", name="Toyota Camry", year="2017", prices={12: 135000},
         line="Smooth and easy. Good for meetings, errands and airport runs.",
         photos=["camry-2017", "camry-2017-rear"], seats="4 passengers"),
    dict(id="electric-comfort", group="electric", name="Electric Comfort", year="", prices={2: 29000, 6: 81000, 8: 106000, 12: 150000},
         line="Quiet, cool and smooth. Easy everyday rides around Lagos.",
         photos=["electric-comfort", "electric-comfort-rear"], seats="4 passengers"),
    dict(id="electric-executive", group="electric", name="Electric Executive", year="", prices={2: 44000, 6: 118000, 8: 155000, 12: 225000},
         line="A sleek electric sedan for meetings and business days.",
         photos=["electric-sedan"], seats="4 passengers"),
    dict(id="electric-premium", group="electric", name="Electric Premium", year="", prices={2: 57000, 6: 156000, 8: 206000, 12: 300000},
         line="Roomy electric MPV with lounge seats. Great for families and guests.",
         photos=["electric-mpv", "electric-inside"], seats="6 passengers"),
    dict(id="prado-2017", group="suv", name="Toyota Prado", year="2017", prices={12: 170000},
         line="Roomy, with screens in the back.",
         photos=["prado-2017", "prado-2017-inside"], seats="6 passengers"),
    dict(id="prado-2023", group="suv", name="Toyota Prado", year="2023", prices={12: 225000},
         line="Spacious and comfortable for long Lagos days.",
         photos=["prado-2023", "prado-2023-inside"], seats="6 passengers"),
    dict(id="prado-2026", group="suv", name="Toyota Prado", year="2026", prices=None,
         line="The newest Prado. Bold outside, modern inside.",
         photos=["prado-2026", "prado-2026-inside"], seats="6 passengers"),
    dict(id="lexus-lx570", group="luxury", name="Lexus LX 570", year="2019", prices={12: 495000},
         line="Full luxury. Screens in the back. Made for VIP days.",
         photos=["lexus-lx570", "lexus-lx570-front"], seats="6 passengers"),
    dict(id="gle-450", group="luxury", name="Mercedes-Benz GLE 450", year="2020", prices={12: 480000},
         line="Sleek and powerful, for days that need to impress.",
         photos=[], seats="4 passengers"),
    dict(id="range-rover-2023", group="luxury", name="Range Rover", year="2023", prices=None,
         line="Our top ride, for weddings, guests and big moments.",
         photos=[], seats="4 passengers"),
    dict(id="sprinter", group="groups", name="Mercedes-Benz Sprinter", year="", prices={6: 505000, 12: 825000},
         line="Room for the whole group. Weddings, events, staff and airport runs.",
         photos=[], seats=""),
]
GROUPS = [("everyday", "Everyday"), ("electric", "Electric"), ("suv", "Prado SUVs"), ("luxury", "Luxury"), ("groups", "Groups")]
TIER_HOURS = (2, 6, 8, 12)
HOME_CARS = ["camry-2017", "prado-2023", "lexus-lx570", "electric"]

# ---- helpers ---------------------------------------------------------------
e = html.escape
def naira(n): return "&#8358;" + f"{n:,}"
def default_hours(c): return min(c["prices"])
def price_html(c):
    if not c["prices"]: return '<span class="price price--ask">Ask for price</span>'
    h = default_hours(c)
    return f'<span class="price"><small>From</small> <b data-price>{naira(c["prices"][h])}</b><em>for <span data-hours>{h}</span> hours</em></span>'
def hours_picker(c):
    if not c["prices"] or len(c["prices"]) < 2: return ""
    h0 = default_hours(c)
    btns = "".join(f'<button type="button" role="radio" aria-checked="{"true" if h == h0 else "false"}" data-h="{h}" data-p="{p}">{h}h</button>' for h, p in sorted(c["prices"].items()))
    return f'<div class="hours" role="radiogroup" aria-label="Hours for {e(car_title(c))}">{btns}<span class="hours-pill" aria-hidden="true"></span></div>'
def car_title(c): return f'{c["name"]} {c["year"]}' if c["year"][:1].isdigit() else c["name"]
def wa(text): return f"https://wa.me/{PHONE_INTL}?text=" + urllib.parse.quote(text)
WA_HELLO = wa("Hi Zenvoy, I'd like to book a ride.")
WA_CORP = wa("Hi Zenvoy, I'd like to talk about rides for my company.\n\nCompany:\nWhat we need:\n")

ICON = {
 "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22c5.46 0 9.91-4.45 9.91-9.91S17.5 2 12.04 2Zm0 18.15a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.23 8.25-8.23a8.23 8.23 0 0 1 8.24 8.24c0 4.54-3.7 8.23-8.24 8.23Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.24-.64.8-.78.97-.14.16-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.15.17-.25.25-.41.08-.17.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.4-.42-.56-.43h-.47c-.16 0-.43.06-.65.31-.22.25-.86.84-.86 2.05s.88 2.38 1 2.54c.12.17 1.73 2.64 4.19 3.7.59.25 1.04.4 1.4.52.59.19 1.12.16 1.55.1.47-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.11-.22-.17-.47-.29Z"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2Z"/></svg>',
 "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.2" fill="currentColor"/></svg>',
 "tt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.6 2h-3.3v13.2a2.9 2.9 0 1 1-2.1-2.8V9a6.3 6.3 0 1 0 5.4 6.2V8.6a8 8 0 0 0 4.7 1.5V6.8a4.7 4.7 0 0 1-4.7-4.8Z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4.5" width="19" height="15" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m3 6 9 7 9-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 "plus": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 "left": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 "right": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

NAV = [("/cars/", "Cars"), ("/corporate/", "Corporate"), ("/faq/", "FAQ"), ("/contact/", "Contact")]

GA_ID = "G-K4NLCDB1BT"
GA_TAG = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{GA_ID}");</script>"""

def head(title, desc, path, extra=""):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GA_TAG}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0E4A36">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zenvoy Mobility">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/jakarta-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v=6">
<script>document.documentElement.classList.add("js");setTimeout(function(){{document.documentElement.classList.add("ready")}},2600)</script>
{extra}</head>
"""

def header(active):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<body>
<div class="curtain" aria-hidden="true"><img src="/assets/img/logo/mark-cream.png" alt="" width="84" height="83"><svg class="curtain-road" viewBox="0 0 200 4"><line x1="0" y1="2" x2="200" y2="2"/></svg></div>
<div class="progress" aria-hidden="true"></div>
<div class="cursor" aria-hidden="true"></div>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="/" aria-label="Zenvoy Mobility, home"><img src="/assets/img/logo/lockup-forest.png" alt="Zenvoy Mobility" width="190" height="40"></a>
    <nav class="nav" id="nav" aria-label="Main">{links}<a class="btn btn--small nav-book" href="/contact/#book">Book a ride</a></nav>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav"><span></span><span></span><span class="sr">Menu</span></button>
  </div>
</header>
<main id="main">
"""

def footer():
    return f"""</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <img src="/assets/img/logo/lockup-cream.png" alt="Zenvoy Mobility" width="210" height="44" loading="lazy">
      <p class="footer-line">Your ride in Lagos and Ibadan, booked in one message.</p>
    </div>
    <div>
      <h2 class="footer-h">Book or ask</h2>
      <ul class="footer-list">
        <li><a href="{WA_HELLO}" target="_blank" rel="noopener">{ICON['wa']}WhatsApp {PHONE_SHOW}</a></li>
        <li><a href="tel:+{PHONE_INTL}">{ICON['phone']}Call {PHONE_SHOW}</a></li>
        <li><a href="mailto:{EMAIL}">{ICON['mail']}{EMAIL}</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-h">Follow us</h2>
      <ul class="footer-list">
        <li><a href="{INSTAGRAM}" target="_blank" rel="noopener">{ICON['ig']}Instagram @ridezenvoy</a></li>
        <li><a href="{TIKTOK}" target="_blank" rel="noopener">{ICON['tt']}TikTok @ridezenvoy</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-h">Pages</h2>
      <ul class="footer-list footer-list--plain">
        <li><a href="/cars/">Cars and prices</a></li><li><a href="/corporate/">For companies</a></li>
        <li><a href="/faq/">Questions</a></li><li><a href="/contact/">Contact and booking</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-big" aria-hidden="true" data-reveal>ZENVOY</div>
  <div class="wrap footer-base"><span>&copy; <span data-year>2026</span> Zenvoy Mobility, Lagos and Ibadan</span></div>
</footer>
<a class="float-wa" href="{WA_HELLO}" target="_blank" rel="noopener" aria-label="Chat with Zenvoy on WhatsApp">{ICON['wa']}</a>
<script src="/assets/js/site.js?v=6" defer></script>
</body>
</html>
"""

def img(name, alt, cls="", eager=False, w=810, h=608):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="/assets/img/cars/{name}.jpg" alt="{e(alt)}" width="{w}" height="{h}" {load} decoding="async">'

def no_photo(c):
    return f'<div class="car-noimg" role="img" aria-label="{e(car_title(c))}"><img src="/assets/img/logo/mark-cream.png" alt="" width="72" height="72" loading="lazy"><span>{e(c["name"])}</span>{f'<em>{e(c["year"])}</em>' if c["year"] else ""}</div>'

def car_card(c, compact=False):
    pic = img(c["photos"][0], car_title(c)) if c["photos"] else no_photo(c)
    tiers = ""
    if c.get("tiers") and not compact:
        k = lambda n: "&#8358;" + f"{n // 1000}k"
        head_row = '<tr><th scope="col">Hours</th>' + "".join(f'<th scope="col">{h}</th>' for h in TIER_HOURS) + "</tr>"
        rows = "".join(f'<tr><th scope="row">{t}</th>' + "".join(f"<td>{k(v)}</td>" for v in ps) + "</tr>" for t, ps in c["tiers"])
        tiers = f'<table class="tiers"><thead>{head_row}</thead><tbody>{rows}</tbody></table>'
    thumbs = ""
    if len(c["photos"]) > 1:
        thumbs = f'<span class="car-count">{len(c["photos"])} photos</span>'
    yr = f'<span class="car-year">{e(c["year"])}</span>' if c["year"] else ""
    gal = ",".join(c["photos"])
    return f"""<article class="car" id="{c['id']}" data-group="{c['group']}" data-gallery="{gal}" data-title="{e(car_title(c))}" data-reveal>
  <div class="car-media" data-tilt>{pic}{'<button class="car-zoom" type="button" aria-label="See photos of ' + e(car_title(c)) + '">' + ICON['plus'] + '</button>' if c['photos'] else ''}{thumbs}</div>
  <div class="car-body">
    <h3 class="car-name">{e(c['name'])} {yr}</h3>
    <p class="car-line">{e(c['line'])}</p>
    {tiers}
    <div class="car-foot">{price_html(c)}<a class="btn btn--small" href="/contact/?car={c['id']}{'&amp;hours=' + str(default_hours(c)) if c['prices'] else ''}#book" data-book>Book this car</a></div>
  </div>
</article>"""

def booking_form(title="Book a ride", intro="Fill this in and tap send. It opens WhatsApp with your details ready, so you just press send there."):
    opts = '<option value="">Choose a car</option>' + "".join(f'<option value="{c["id"]}">{e(car_title(c))}</option>' for c in CARS) + '<option value="not-sure">Not sure, help me choose</option>'
    return f"""<section class="book" id="book" aria-labelledby="book-title">
  <div class="wrap book-grid">
    <div class="book-intro">
      <p class="eyebrow">Book in one minute</p>
      <h2 id="book-title">{e(title)}</h2>
      <p>{e(intro)}</p>
      <p class="book-note">We reply with your price and confirm your car before the ride. Nothing is booked until you say yes.</p>
      <p class="book-alt">Prefer to talk? <a href="tel:+{PHONE_INTL}">Call {PHONE_SHOW}</a></p>
    </div>
    <form class="form" id="book-form" novalidate data-phone="{PHONE_INTL}" data-prices='{e(json.dumps({c["id"]: c["prices"] for c in CARS}))}'>
      <div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required maxlength="60"></div>
      <div class="field"><label for="f-city">City</label><select id="f-city" name="city" required><option value="Lagos">Lagos</option><option value="Ibadan">Ibadan</option></select></div>
      <div class="field"><label for="f-car">Car</label><select id="f-car" name="car" required>{opts}</select></div>
      <div class="field-row">
        <div class="field"><label for="f-date">Date</label><input id="f-date" name="date" type="date" required></div>
        <div class="field"><label for="f-time">Pickup time</label><input id="f-time" name="time" type="time" required></div>
      </div>
      <div class="field"><label for="f-hours">How long</label><select id="f-hours" name="hours" required><option value="">Choose how long</option><option value="2">2 hours</option><option value="6">6 hours</option><option value="8">8 hours</option><option value="12">12 hours</option><option value="days">More than one day</option><option value="unsure">Not sure, help me choose</option></select></div>
      <p class="estimate" id="estimate" aria-live="polite" hidden></p>
      <div class="field"><label for="f-from">Pickup place</label><input id="f-from" name="from" placeholder="For example: Lekki Phase 1 or Bodija" required maxlength="120"></div>
      <div class="field"><label for="f-to">Where to <span class="opt">(optional)</span></label><input id="f-to" name="to" maxlength="120"></div>
      <div class="field"><label for="f-note">Anything else <span class="opt">(optional)</span></label><textarea id="f-note" name="note" rows="3" maxlength="400" placeholder="Number of people, flight number, number of days"></textarea></div>
      <p class="form-error" id="form-error" role="alert" hidden>Please fill in your name, car, date, pickup time, how long and pickup place.</p>
      <button class="btn btn--block" type="submit">{ICON['wa']}Send on WhatsApp</button>
    </form>
  </div>
</section>
"""

def jsonld():
    data = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": SITE + "/#business",
            "name": "Zenvoy Mobility", "description": "Car and driver hire in Lagos and Ibadan. Book electric cars, a Camry, Prados and luxury SUVs on WhatsApp.",
            "url": SITE + "/", "telephone": "+" + PHONE_INTL, "email": EMAIL, "image": SITE + "/assets/img/og-cover.jpg",
            "logo": SITE + "/assets/img/logo/mark-forest.png", "priceRange": "&#8358;&#8358;&#8358;",
            "areaServed": [{"@type": "City", "name": "Lagos"}, {"@type": "City", "name": "Ibadan"}],
            "address": {"@type": "PostalAddress", "addressLocality": "Lagos", "addressCountry": "NG"},
            "sameAs": [INSTAGRAM, TIKTOK]}
    return '<script type="application/ld+json">' + json.dumps(data).replace("&#8358;", "₦") + "</script>\n"

def write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f: f.write(content)
    print("wrote", os.path.relpath(full, ROOT))

BY_ID = {c["id"]: c for c in CARS}

# ---- pages -----------------------------------------------------------------
SKY_FAR = "M0 220 L0 200 L0 141 L46 141 L46 92 L76 92 L76 75 L79 84 L79 92 L80 156 L119 156 L119 142 L122 147 L122 156 L120 90 L151 90 L157 132 L190 132 L194 87 L223 87 L223 155 L263 155 L264 107 L308 107 L308 98 L311 90 L311 107 L310 147 L347 147 L352 113 L390 113 L390 94 L393 104 L393 113 L394 81 L423 81 L423 63 L426 65 L426 81 L426 101 L472 101 L475 122 L524 122 L524 112 L527 103 L527 122 L530 150 L571 150 L575 117 L632 117 L634 145 L664 145 L665 141 L712 141 L715 151 L743 151 L747 117 L793 117 L797 86 L854 86 L854 126 L885 126 L890 153 L920 153 L922 124 L976 124 L981 158 L1029 158 L1031 82 L1067 82 L1067 74 L1070 71 L1070 82 L1073 144 L1117 144 L1120 97 L1171 97 L1171 82 L1174 83 L1174 97 L1175 143 L1218 143 L1200 200 L1200 220 Z"
SKY_NEAR = "M0 220 L0 210 L0 164 L50 164 L55 160 L113 160 L119 139 L189 139 L190 157 L262 157 L262 149 L265 149 L265 157 L264 163 L341 163 L341 143 L344 143 L344 163 L342 146 L396 146 L396 127 L399 126 L399 146 L399 162 L478 162 L478 149 L481 146 L481 162 L481 183 L565 183 L567 181 L608 181 L608 139 L655 139 L658 155 L708 155 L711 181 L782 181 L782 173 L785 166 L785 181 L788 186 L843 186 L844 139 L927 139 L933 133 L1021 133 L1026 183 L1070 183 L1074 178 L1138 178 L1139 164 L1213 164 L1200 210 L1200 220 Z"

def split_words(text):
    """Wraps each word so the headline can rise in word by word."""
    out = []
    for i, w in enumerate(text.split(" ")):
        if w and w[-1] in ",.!?":
            w = w[:-1] + f'<span class="pn">{w[-1]}</span>'
        out.append(f'<span class="w"><span style="--i:{i}">{w}</span></span>')
    return " ".join(out)

def marquee():
    names = ["Toyota Camry", "Electric cars", "Toyota Prado", "Lexus LX 570", "Mercedes-Benz GLE 450", "Range Rover", "Mercedes-Benz Sprinter", "Airport pickups", "Weddings", "Business days", "Nights out"]
    item = "".join(f'<span>{n}</span><img src="/assets/img/logo/mark-cream.png" alt="" width="22" height="22" loading="lazy">' for n in names)
    return f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{item}{item}</div></div>'

def page_home():
    cards = "\n".join(car_card(c, compact=True) for c in CARS)
    uses = [("Airport pickups", "Landing in Lagos? Your driver waits for you at arrivals.", "lexus-lx570-front"),
            ("Weddings and events", "Arrive looking good, and leave without stress.", "prado-2026"),
            ("Business days", "Meetings across town with one car that stays with you.", "camry-2017"),
            ("Nights out", "Concerts, dinners and parties. Your ride is outside when you are ready.", "prado-2023"),
            ("Guests and family", "Visitors in town? We move them around for you.", "electric-mpv"),
            ("Trips out of town", "Ask us. We'll give you a price for the trip.", "prado-2017")]
    use_html = "".join(f'<li class="use"><div class="use-img">{img(ph, "")}</div><div class="use-text"><h3>{a}</h3><p>{b}</p></div></li>' for a, b, ph in uses)
    body = f"""
<section class="hero hero--stage">
  <div class="wrap hero-head">
    <div class="hero-copy">
      <p class="eyebrow hero-in" style="--d:.1s">Car and driver hire in Lagos and Ibadan</p>
      <h1 class="split">{split_words("Your ride in Lagos and Ibadan, booked in one message.")}</h1>
    </div>
    <div class="hero-aside">
      <p class="lead hero-in" style="--d:.6s">Clean cars and calm drivers, from electric cars to Prados and luxury SUVs. Pick a car, tell us when, and we confirm on WhatsApp.</p>
      <div class="hero-actions hero-in" style="--d:.75s">
        <a class="btn btn--shine" href="#book" data-magnetic>Book a ride {ICON['arrow']}</a>
        <a class="btn btn--ghost" href="/cars/" data-magnetic>See cars and prices</a>
      </div>
    </div>
  </div>
  <div class="wrap">
    <div class="stage" aria-hidden="true">
      <svg class="sky sky--far" viewBox="0 0 1200 220" preserveAspectRatio="none"><path d="{SKY_FAR}"/></svg>
      <svg class="sky sky--near" viewBox="0 0 1200 220" preserveAspectRatio="none"><path d="{SKY_NEAR}"/></svg>
      <div class="sun"></div>
      <div class="asphalt"><div class="lane"></div><div class="kerb"></div></div>
      <button class="roll" type="button" aria-label="Toyota Prado 2017. Tap to rev it">
        <span class="roll-shadow"></span>
        <span class="roll-beam"></span>
        <img class="roll-body" src="/assets/img/roll/prado-2017-side.webp" alt="" width="760" height="328" fetchpriority="high">
        <img class="roll-wheel roll-wheel--back" src="/assets/img/roll/wheel-0.webp" alt="" width="84" height="84">
        <img class="roll-wheel roll-wheel--front" src="/assets/img/roll/wheel-1.webp" alt="" width="86" height="86">
      </button>
      <p class="stage-tag"><span class="dot"></span>Toyota Prado 2017 <a href="/cars/#prado-2017">See this car {ICON['arrow']}</a></p>
    </div>
    <ul class="trust hero-in" style="--d:1s">
      <li>Price confirmed before you ride</li>
      <li>Every car comes with a driver</li>
      <li>Fast replies on WhatsApp</li>
    </ul>
  </div>
</section>

{marquee()}

<section class="section" id="cars">
  <div class="wrap">
    <div class="section-head">
      <div><p class="eyebrow">Our cars</p><h2>Pick the ride that fits your day.</h2></div>
      <div class="rail-ctrl"><button class="rail-btn" type="button" data-rail="-1" aria-label="Previous cars">{ICON['left']}</button><button class="rail-btn" type="button" data-rail="1" aria-label="Next cars">{ICON['right']}</button></div>
    </div>
  </div>
  <div class="rail" tabindex="0" aria-label="Our cars, scroll sideways">{cards}</div>
  <div class="wrap rail-foot"><div class="rail-bar"><span></span></div><a class="link" href="/cars/">All cars and prices {ICON['arrow']}</a></div>
</section>

<section class="section section--tint how">
  <div class="wrap how-grid">
    <div class="how-intro"><p class="eyebrow">How it works</p><h2>Three steps. That's it.</h2><p class="lead">From your first message to the moment your driver pulls up.</p></div>
    <ol class="steps steps--road">
      <li><span class="step-n">1</span><h3>Pick a car</h3><p>Choose from electric cars, a Camry, Prados or luxury SUVs.</p></li>
      <li><span class="step-n">2</span><h3>Tell us when and where</h3><p>Send the date, time and pickup place with the form below or on WhatsApp.</p></li>
      <li><span class="step-n">3</span><h3>We confirm, you ride</h3><p>We send your price and car details. Your driver arrives on time.</p></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">What people book us for</p><h2>Wherever you are going in Lagos or Ibadan.</h2></div></div>
    <ul class="uses uses--cards">{use_html}</ul>
  </div>
</section>

{booking_form()}

<section class="band">
  <div class="wrap band-row">
    <div><p class="eyebrow eyebrow--light">For companies</p><h2>Rides for your staff, guests and events.</h2><p>One contact for every ride your company needs.</p></div>
    <a class="btn btn--light" href="/corporate/" data-magnetic>Zenvoy for companies {ICON['arrow']}</a>
  </div>
</section>
{gallery_dialog()}
"""
    write("/", head("Zenvoy Mobility | Car and driver hire in Lagos and Ibadan", "Book a car with a driver in Lagos or Ibadan on WhatsApp. Electric cars, Toyota Camry, Prado 2017, 2023 and 2026, Lexus LX 570 and luxury SUVs.", "/", jsonld()) + header("/") + body + footer())

def gallery_dialog():
    return f"""<dialog class="gallery" id="gallery" aria-label="Car photos">
  <div class="gallery-top"><h2 class="gallery-title"></h2><button class="gallery-close" type="button" aria-label="Close">&times;</button></div>
  <div class="gallery-track"></div>
  <div class="gallery-nav"><button class="rail-btn" type="button" data-g="-1" aria-label="Previous photo">{ICON['left']}</button><span class="gallery-count"></span><button class="rail-btn" type="button" data-g="1" aria-label="Next photo">{ICON['right']}</button></div>
  <a class="btn gallery-book" href="/contact/#book">Book this car</a>
</dialog>"""

def page_cars():
    cards = "\n".join(car_card(c) for c in CARS)
    tabs = '<button type="button" class="tab is-on" data-filter="all">All cars</button>' + "".join(f'<button type="button" class="tab" data-filter="{g}">{t}</button>' for g, t in GROUPS)
    body = f"""
<section class="page-hero page-hero--cars">
  <div class="wrap">
    <p class="eyebrow">Cars and prices</p>
    <h1 class="split">{split_words("Our cars")}</h1>
    <p class="lead">Every car comes with a driver. Each car shows a starting price for Lagos. For Ibadan, ask us on WhatsApp. We confirm your exact price on WhatsApp before you ride.</p>
    <div class="tabs" role="toolbar" aria-label="Show cars">{tabs}<span class="tab-pill" aria-hidden="true"></span></div>
  </div>
</section>
<div class="wrap cars-page">
  <div class="car-list" id="car-list">{cards}</div>
</div>
{booking_form("Ready to book?")}
{gallery_dialog()}
"""
    write("/cars/", head("Cars and prices | Zenvoy Mobility, Lagos and Ibadan", "See Zenvoy's cars and starting prices: electric cars, Toyota Camry, Prado 2017, 2023 and 2026, Lexus LX 570, Mercedes GLE 450, Range Rover and Mercedes Sprinter. Every car comes with a driver.", "/cars/") + header("/cars/") + body + footer())

def page_corporate():
    points = [("One contact", "Message one number for every ride. No more calling around for drivers."),
              ("For everyone you move", "Executives, staff, visiting clients, guests and event delegates."),
              ("Cars for a day or a week", "Book one ride, a full day, or a car for as many days as you need."),
              ("Rates agreed in advance", "We agree your rates and how you pay before the first ride.")]
    p = "".join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in points)
    body = f"""
<section class="page-hero">
  <div class="wrap narrow">
    <p class="eyebrow">For companies</p>
    <h1 class="split">{split_words("Rides for your team, handled.")}</h1>
    <p class="lead">Your team shouldn't spend the morning finding cars. Tell us who needs to go where, and we take care of it.</p>
    <div class="hero-actions">
      <a class="btn" href="{WA_CORP}" target="_blank" rel="noopener">{ICON['wa']}Talk to us on WhatsApp</a>
      <a class="btn btn--ghost" href="mailto:{EMAIL}?subject=Zenvoy%20for%20companies">Email us</a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap corp-grid">
    <div class="corp-media">{img("lexus-lx570", "Black Lexus LX 570 parked in front of a white building")}</div>
    <ul class="uses uses--two">{p}</ul>
  </div>
</section>
<section class="section section--tint">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">Good for</p><h2>What companies use us for</h2></div></div>
    <ul class="chips"><li>Airport pickups for guests</li><li>Board and client meetings</li><li>Staff transport</li><li>Conferences and launches</li><li>Weddings and private events</li><li>Visiting executives</li></ul>
  </div>
</section>
<section class="band">
  <div class="wrap band-row">
    <div><h2>Let's set it up.</h2><p>Send your company name and what you need. We reply with a plan and rates.</p></div>
    <a class="btn btn--light" href="{WA_CORP}" target="_blank" rel="noopener">{ICON['wa']}Message us</a>
  </div>
</section>
"""
    write("/corporate/", head("For companies | Zenvoy Mobility, Lagos and Ibadan", "Car and driver hire for companies in Lagos and Ibadan: staff, executives, visiting clients and events. One contact, rates agreed in advance.", "/corporate/") + header("/corporate/") + body + footer())

FAQ = [
    ("Booking", [
        ("How do I book?", "Pick a car, then fill in the booking form or send us a message on WhatsApp. We confirm your car and price, and your driver shows up on time."),
        ("How soon can I get a car?", "Often the same day. Book ahead to get the car you want."),
        ("Can I book for just a few hours?", "Yes. Electric cars start from 2 hours. Tell us how long you need any car and we'll send your price."),
        ("Can I keep a car for more than one day?", "Yes. Tell us how many days and we'll send you a price."),
    ]),
    ("Price and payment", [
        ("What does the price include?", "The car and a driver. You get your exact price before you ride, so there are no surprises."),
        ("Why do prices say \u201cfrom\u201d?", "Your final price depends on the car, how long you need it and where you're going. We confirm it on WhatsApp before you book."),
        ("How do I pay?", "We share how to pay when we confirm your booking."),
    ]),
    ("Trips", [
        ("Do you do airport pickups?", "Yes. Send your flight time and airport, and your driver will be waiting."),
        ("Do you have cars in Ibadan?", "Yes. You can book a car with a driver in Ibadan too. Message us on WhatsApp for Ibadan prices."),
        ("Do you go outside Lagos and Ibadan?", "Ask us. We'll send you a price for the trip."),
        ("Do you work with companies?", "Yes. We handle rides for staff, guests and events, with rates agreed upfront."),
    ]),
]
FAQ_ALL = [qa for _, items in FAQ for qa in items]

def page_faq():
    groups = ""
    for title, items in FAQ:
        qs = "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items)
        groups += f'<div class="faq-group"><h2>{e(title)}</h2>{qs}</div>'
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_ALL]}
    body = f"""
<section class="page-hero">
  <div class="wrap"><p class="eyebrow">Questions</p><h1 class="split">{split_words("Good to know.")}</h1><p class="lead">Quick answers before you book.</p></div>
</section>
<section class="section section--tight">
  <div class="wrap faq-grid">
    <aside class="faq-side">
      <div class="faq-card">
        <h2>Still have a question?</h2>
        <p>We reply fast on WhatsApp.</p>
        <a class="btn btn--small" href="{WA_HELLO}" target="_blank" rel="noopener">{ICON['wa']}Message us</a>
      </div>
    </aside>
    <div class="faq">{groups}</div>
  </div>
</section>
"""
    write("/faq/", head("Questions | Zenvoy Mobility, Lagos and Ibadan", "How to book a car and driver with Zenvoy in Lagos and Ibadan: prices, payment, airport pickups, trips out of town and rides for companies.", "/faq/", '<script type="application/ld+json">' + json.dumps(ld) + "</script>\n") + header("/faq/") + body + footer())

def page_contact():
    body = f"""
<section class="page-hero">
  <div class="wrap narrow"><p class="eyebrow">Contact</p><h1 class="split">{split_words("Book a ride or ask us anything.")}</h1><p class="lead">The fastest way to reach us is WhatsApp.</p></div>
</section>
<section class="section section--tight">
  <div class="wrap contact-grid">
    <a class="contact-card" href="{WA_HELLO}" target="_blank" rel="noopener">{ICON['wa']}<span>WhatsApp</span><strong>{PHONE_SHOW}</strong></a>
    <a class="contact-card" href="tel:+{PHONE_INTL}">{ICON['phone']}<span>Call</span><strong>{PHONE_SHOW}</strong></a>
    <a class="contact-card" href="{INSTAGRAM}" target="_blank" rel="noopener">{ICON['ig']}<span>Instagram</span><strong>@ridezenvoy</strong></a>
    <a class="contact-card" href="{TIKTOK}" target="_blank" rel="noopener">{ICON['tt']}<span>TikTok</span><strong>@ridezenvoy</strong></a>
    <a class="contact-card" href="mailto:{EMAIL}">{ICON['mail']}<span>Email</span><strong>hellozenvoy<wbr>@gmail.com</strong></a>
  </div>
</section>
{booking_form()}
"""
    write("/contact/", head("Contact and booking | Zenvoy Mobility, Lagos and Ibadan", "Book a car with a driver in Lagos or Ibadan. WhatsApp or call 0810 721 7858, or fill in the booking form.", "/contact/") + header("/contact/") + body + footer())

def page_404():
    body = f"""
<section class="page-hero page-hero--center">
  <div class="wrap narrow"><p class="eyebrow">Page not found</p><h1>This page took a wrong turn.</h1><p class="lead">Let's get you back on the road.</p>
  <div class="hero-actions hero-actions--center"><a class="btn" href="/">Go to the home page</a><a class="btn btn--ghost" href="/cars/">See our cars</a></div></div>
</section>
"""
    write("/404.html", head("Page not found | Zenvoy Mobility", "This page does not exist.", "/404.html", '<meta name="robots" content="noindex">\n').replace('href="/assets', 'href="/assets') + header("") + body + footer())

def redirect(old, new):
    write(old, f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Zenvoy Mobility</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{new}">
<meta http-equiv="refresh" content="0; url={new}"></head>
<body><p>This page has moved. <a href="{new}">Go to the new page</a>.</p></body></html>
""")

def sitemap():
    urls = ["/", "/cars/", "/corporate/", "/faq/", "/contact/"]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write("/sitemap.xml", xml)

if __name__ == "__main__":
    page_home(); page_cars(); page_corporate(); page_faq(); page_contact(); page_404()
    for old, new in [("/services/", "/cars/"), ("/electric/", "/cars/#electric-comfort"), ("/how-it-works/", "/"), ("/book/", "/contact/#book")]:
        redirect(old, new)
    sitemap()
