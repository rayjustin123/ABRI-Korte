"""Build the Abri Korte booking page from the reservation sheet's taken slots.

rows.txt holds one taken slot per line: date|start|end|status (no guest names).

  python3 build.py rows.txt page.html                 artifact version (no document skeleton)
  python3 build.py rows.txt --site site --url URL     standalone site: site/index.html and site/tabs/*.html

On the website each tab has its own address: /book (the site root's page), /tournament, /rates and /info. The tab
pages are the same page with their own title, description and share preview, written to tabs/<tab>.html and served
at /<tab> by the rewrites in vercel.json. Old links with #rates and so on still work and move to the new address.
"""
import argparse
import datetime as dt
import html as htm
import json
import os

import seo

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKING = {"Confirmed", "Pending", "Completed", "Unpaid", ""}
DAY = 1440
EPOCH = dt.date(1970, 1, 1)
EVENT_HOURS = (6 * 60, 17 * 60)  # the court is closed for a tournament from 6 AM to 5 PM on each of its days


def mins(t):
    t = t.strip().upper()
    hm, ap = t.split(" ")[0], t.split(" ")[-1]
    parts = hm.split(":")
    h, m = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0
    return (h % 12 + (12 if ap == "PM" else 0)) * 60 + m


def absmin(iso, m):
    return (dt.date.fromisoformat(iso) - EPOCH).days * DAY + m


def event_blocks(tourney):
    """The tournament's days as labelled blocks on the booking schedule: [start, end, name], from the tourney config."""
    cfg = (tourney or {}).get("config") or {}
    name = cfg.get("name") or "Tournament"
    return [[absmin(d["date"], EVENT_HOURS[0]), absmin(d["date"], EVENT_HOURS[1]), name] for d in cfg.get("days", [])]


def make_data(rows_path, tourney_path=None):
    tourney = json.load(open(tourney_path, encoding="utf-8")) if tourney_path and os.path.exists(tourney_path) else None
    blocks = []
    for line in open(rows_path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        date, start, end, status = (line.split("|") + ["", "", "", ""])[:4]
        if status.strip() not in BLOCKING:
            continue
        s, e = absmin(date, mins(start)), absmin(date, mins(end))
        if e <= s:
            e += DAY  # runs past midnight
        blocks.append([s, e])
    blocks.sort()
    merged = []
    for s, e in blocks:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    events = event_blocks(tourney)
    now =dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
    return {
        "updatedLabel": now.strftime("%b %-d, %-I:%M %p"),
        "weeks": 8,
        "maxHours": 8,
        "rates": {"weekday": {"day": 200, "night": 350}, "weekend": {"day": 300, "night": 400},
                  "dayStart": 6 * 60, "dayEnd": 17 * 60},
        "rentals": {"paddle": 100, "ball": 100},
        "promo": {"start": "2026-09-11", "end": None, "every": 4},
        "quiet": {"from": 22 * 60, "to": 5 * 60},
        "drinks": [{"name": "Water", "price": 30}, {"name": "Coke", "price": 50},
                   {"name": "Coke Zero", "price": 50}, {"name": "Pocari Sweat", "price": 60}],
        "rules": [
            "Non-marking court shoes only. No street shoes or bare feet.",
            "Free Bluetooth speaker. Keep the volume low after 10 PM.",
            "For comfort room access, please contact our personnel.",
            "Paddles and racquets are available for rent.",
            "Water and drinks for sale. No food on the court surface.",
            "Clean up after your session. Trash goes in the bins.",
            "No smoking or vaping inside the covered court.",
            "Sessions end on the hour. Respect the next group.",
            "Children must be supervised by an adult.",
            "Play at your own risk. Mind your belongings.",
        ],
        "address": "724 Upper Tugbongan, Consolacion, Cebu",
        "maps": "https://www.google.com/maps/search/?api=1&query=724+Upper+Tugbongan+Consolacion+Cebu",
        "fb": "https://www.facebook.com/profile.php?id=61593743265058",
        "messenger": "https://m.me/61593743265058",
        "home": "home/",
        "booked": sorted(merged + events, key=lambda b: b[0]),
        "tourney": tourney,
    }, len(merged)


def fragment(data):
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    assert tpl.count("/*__DATA__*/") == 1
    return tpl.replace("/*__DATA__*/", js)


TITLE = "Abri Korte | Book a Pickleball Court in Consolacion, Cebu"
DESC = "See open court times at Abri Korte, get the price right away, and book on Messenger. Covered pickleball and badminton court in Consolacion, Cebu, open 24 hours."
RESET = (":root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}"
         "body{margin:0}img{max-width:100%}[hidden]{display:none!important}")
TABS = ("tournament", "rates", "info")  # tabs with a page of their own; /book is the site root's page (vercel.json)
# Old links (abrikorte.com/#rates) move to the tab's own address before Analytics counts the visit, so the page
# view carries the new address and no second one is counted when the page script tidies the address.
LEGACY = ("<script>(function(){try{var h=location.hash.slice(1),q=location.search;if(location.pathname!=='/')return;"
          "if(/^(book|tournament|rates|info)$/.test(h))history.replaceState(null,'','/'+h+q);"
          "else if(/^(standings|present)$/.test(h))history.replaceState(null,'','/tournament'+q+'#'+h);"
          "}catch(e){}})();</script>")


def clock(m):
    """'6 AM', '5 PM' from minutes after midnight."""
    h = m // 60 % 24
    return "%d%s %s" % (h % 12 or 12, "" if m % 60 == 0 else ":%02d" % (m % 60), "AM" if h < 12 else "PM")


def heads(data):
    """Title, description, share title and share text for each address of the booking page: "" is the site root
    (also served at /book), the others are the tabs with a page of their own."""
    r, t = data["rates"], data.get("tourney") or {}
    cfg, res = t.get("config") or {}, t.get("results") or {}
    peso = "₱{:,}".format
    promo = data.get("promo") or {}
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date().isoformat()
    deal = ""
    if promo.get("every") and (not promo.get("end") or promo["end"] >= today):
        n = promo["every"]
        deal = " Book %d hours and the %d%s hour is free." % (n, n, {1: "st", 2: "nd", 3: "rd"}.get(n if n < 20 else n % 10, "th"))
    rates = ("Court rates at Abri Korte in Consolacion, Cebu: %s an hour on weekday days and %s at night, %s and %s on "
             "weekends. Day rate runs %s to %s.%s" % (peso(r["weekday"]["day"]), peso(r["weekday"]["night"]),
                                                      peso(r["weekend"]["day"]), peso(r["weekend"]["night"]),
                                                      clock(r["dayStart"]), clock(r["dayEnd"]), deal))
    quiet = data.get("quiet") or {}
    info = "Directions, house rules and drinks at Abri Korte, %s. Open 24 hours" % data["address"]
    info += (", with quiet hours from %s to %s." % (clock(quiet["from"]), clock(quiet["to"]))) if quiet else "."
    name = cfg.get("title") or cfg.get("name") or "Tournaments"
    if res:
        tour = ("Abri Korte | %s Results" % name, res.get("blurb") or "Results and photos from the %s." % name,
                "%s results at Abri Korte" % name)
    else:
        tour = ("Abri Korte | %s" % name, cfg.get("blurb") or "Tournaments at Abri Korte in Consolacion, Cebu.",
                "%s at Abri Korte" % name)
    return {
        "": (TITLE, DESC, "Book the court at Abri Korte", "See open times, get the price, and book on Messenger."),
        "tournament": tour + (tour[1],),
        "rates": ("Abri Korte | Court Rates and Hours, Consolacion, Cebu", rates, "Court rates at Abri Korte", rates),
        "info": ("Abri Korte | Court Info, House Rules and Directions", info, "Find Abri Korte", info),
    }


def standalone(frag, url, tourney=None, path="", page=None):
    """The whole page for the website. path is the tab's own address ("" for the site root) and page its
    (title, description, share title, share text) from heads()."""
    title, desc, og_title, og_desc = page or (TITLE, DESC, "Book the court at Abri Korte",
                                              "See open times, get the price, and book on Messenger.")
    e = lambda s: htm.escape(s, quote=True)
    cut = frag.index("</style>\n") + len("</style>\n")
    head, body = frag[:cut], frag[cut:]
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    base = url.rstrip("/") + "/" if url else ""
    meta = [
        '<meta name="description" content="' + e(desc) + '">',
        '<meta name="theme-color" content="#016FA8">',
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
        '<link rel="manifest" href="site.webmanifest">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Abri Korte">',
        '<meta property="og:title" content="' + e(og_title) + '">',
        '<meta property="og:description" content="' + e(og_desc) + '">',
        '<meta property="og:image" content="' + base + 'og.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if base:
        meta.append('<meta property="og:url" content="' + base + path + '">')
        meta.append('<link rel="canonical" href="' + base + path + '">')
        meta.append(seo.jsonld(tourney))
        head = head.replace("<title>Abri Korte Booking</title>", "<title>" + e(title) + "</title>", 1)
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            + (LEGACY + '\n' + seo.analytics('booking') + '\n' if base else '')
            + '<style>' + RESET + '</style>\n' + head.replace("<title>", "\n".join(meta) + "\n<title>", 1)
            + '</head>\n<body>\n' + (seo.gtm_noscript() + '\n' if base else '') + body + '</body>\n</html>\n')


def write_site(site, data, url):
    """The website's booking pages: index.html (the site root, also served at /book) and tabs/<tab>.html for
    /tournament, /rates and /info, then the sitemap. Returns the pages written, by file name."""
    hs = heads(data)
    data = dict(data, paths=True, titles={"book": hs[""][0], **{k: hs[k][0] for k in TABS}})
    frag = fragment(data)
    tourney = data.get("tourney")
    pages = {"index.html": standalone(frag, url, tourney, "", hs[""])}
    for k in TABS:
        pages["tabs/" + k + ".html"] = standalone(frag, url, tourney, k, hs[k])
    os.makedirs(os.path.join(site, "tabs"), exist_ok=True)
    for name, text in pages.items():
        assert "—" not in text, "em dash in " + name
        open(os.path.join(site, name), "w", encoding="utf-8").write(text)
    seo.write_sitemap(site)
    return pages


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rows")
    ap.add_argument("out", nargs="?", default="abri-korte-booking.html")
    ap.add_argument("--site")
    ap.add_argument("--url", default="")
    ap.add_argument("--tourney", default=os.path.join(HERE, "tourney.json"))
    a = ap.parse_args()
    data, n = make_data(a.rows, a.tourney)
    if not a.site:
        data["home"] = "https://abrikorte.com/home/"
        data["assets"] = "https://abrikorte.com/"  # the rally photos, from the live site
    frag = fragment(data)
    assert "—" not in frag, "em dash in page"
    if a.site:
        os.makedirs(a.site, exist_ok=True)
        pages = write_site(a.site, data, a.url)
        print(f"{n} taken blocks, updated {data['updatedLabel']}, {len(pages['index.html']):,} bytes -> "
              f"{a.site}/index.html and {', '.join(p for p in pages if p != 'index.html')}")
    else:
        open(a.out, "w", encoding="utf-8").write(frag)
        print(f"{n} taken blocks, updated {data['updatedLabel']}, {len(frag):,} bytes -> {a.out}")
