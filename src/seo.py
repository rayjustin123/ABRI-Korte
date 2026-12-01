"""Search engine and tracking pieces shared by both pages: structured data (JSON-LD), the sitemap and the tags.

The booking page (src/build.py) and the home page (src/home/build_home.py) both put business() in their head,
plus event() while a tournament is coming up, so Google can show the court and the tournament.
write_sitemap() rewrites sitemap.xml at the site root with today's date whenever a page is rebuilt.
robots.txt at the site root is a plain file that points crawlers to the sitemap.
analytics(page) is Google Tag Manager, Google Analytics and the tracker in src/track.js; gtm_noscript() goes right
after <body>. Only the live-site builds include them, so previews and copies send nothing.
"""
import datetime as dt
import json
import os

SITE = "https://abrikorte.com/"
NAME = "Abri Korte"
PAGES = ["", "tournament", "rates", "info", "home/"]  # paths under SITE that belong in the sitemap (/book is the same page as /)
MANILA = dt.timezone(dt.timedelta(hours=8))
ADDRESS = {
    "@type": "PostalAddress",
    "streetAddress": "724 Upper Tugbongan",
    "addressLocality": "Consolacion",
    "addressRegion": "Cebu",
    "addressCountry": "PH",
}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# Google Analytics: account "Abri Korte", property "abrikorte.com", web stream https://abrikorte.com.
# Google upgraded this tag to a Tag Manager container of its own (GTM-MMDLW34Q, under the stream's Configure tag
# settings): it sends the page view by itself and ignores on-page config parameters. gtag.js is loaded with
# l=gaLayer so its commands stay out of the dataLayer that GTM_ID reads (see src/track.js).
GA_ID = "G-QF5734CMTE"
# Google Tag Manager: account "Abri Korte", web container "abrikorte.com". It loads Microsoft Clarity
# (tag "Microsoft Clarity", project "Abri Korte", id zm8t6j0ra3). Google Analytics stays in the page code, so the
# container must not get a Google tag for GA_ID too, or every visit would count twice.
GTM_ID = "GTM-5FH7TFZ2"
CLARITY_ID = "zm8t6j0ra3"
HERE = os.path.dirname(os.path.abspath(__file__))


def analytics(page):
    """Tag Manager, then Google Analytics (gtag.js) and the tracker (src/track.js), for the <head>.
    page names the page in every event ("booking" or "home")."""
    track = open(os.path.join(HERE, "track.js"), encoding="utf-8").read()
    return ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
            "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
            "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);"
            "})(window,document,'script','dataLayer','%s');</script>\n" % GTM_ID
            + '<script async src="https://www.googletagmanager.com/gtag/js?id=%s&amp;l=gaLayer"></script>\n' % GA_ID
            + "<script>window.AK={ga:'%s',page:'%s'};\n%s</script>" % (GA_ID, page, track.strip()))


def gtm_noscript():
    """Tag Manager's fallback for browsers without JavaScript, right after <body>."""
    return ('<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s" height="0" width="0" '
            'style="display:none;visibility:hidden"></iframe></noscript>' % GTM_ID)


def business():
    """The court as a sports venue: name, address, open 24 hours, price range and social profiles."""
    return {
        "@context": "https://schema.org",
        "@type": "SportsActivityLocation",
        "@id": SITE + "#court",
        "name": NAME,
        "description": ("One covered pickleball and badminton court in Upper Tugbongan, Consolacion, Cebu. "
                        "Open 24 hours. See open times and rates, then book on Messenger."),
        "url": SITE,
        "image": SITE + "og.png",
        "logo": SITE + "icon-512.png",
        "address": ADDRESS,
        "hasMap": "https://www.google.com/maps/search/?api=1&query=724+Upper+Tugbongan+Consolacion+Cebu",
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": DAYS,
                                       "opens": "00:00", "closes": "23:59"}],
        "priceRange": "₱200 to ₱400 per hour",
        "currenciesAccepted": "PHP",
        "sameAs": ["https://www.facebook.com/ABRIKorteCebu", "https://www.instagram.com/abri.korte/"],
    }


def event(tourney, end_minutes=17 * 60):
    """The tournament as a SportsEvent while its last day is today or later, else None."""
    cfg = (tourney or {}).get("config") or {}
    days = sorted(cfg.get("days") or [], key=lambda d: d["date"])
    if not days or days[-1]["date"] < dt.datetime.now(MANILA).date().isoformat():
        return None
    first, last = days[0], days[-1]
    fees = [c.get("fee") for c in cfg.get("cats", []) if c.get("fee")]
    ev = {
        "@context": "https://schema.org",
        "@type": "SportsEvent",
        "name": cfg.get("name") or "Abri Korte tournament",
        "sport": "Pickleball",
        "startDate": "%sT%s:00+08:00" % (first["date"], first.get("start", "07:00")),
        "endDate": "%sT%02d:%02d:00+08:00" % (last["date"], end_minutes // 60, end_minutes % 60),
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {"@type": "SportsActivityLocation", "@id": SITE + "#court", "name": NAME, "address": ADDRESS},
        "image": [SITE + "og.png"],
        "url": SITE + "tournament",
        "organizer": {"@type": "Organization", "name": NAME, "url": SITE},
    }
    if cfg.get("blurb"):
        ev["description"] = cfg["blurb"]
    if fees:
        offer = {"@type": "Offer", "price": str(min(fees)), "priceCurrency": "PHP",
                 "availability": "https://schema.org/InStock", "url": SITE + "tournament"}
        if cfg.get("regDeadline"):
            offer["validThrough"] = cfg["regDeadline"] + "T23:59:00+08:00"
        ev["offers"] = offer
    return ev


def jsonld(tourney=None):
    """<script type="application/ld+json"> tags for the head: the court, plus the tournament when one is coming up."""
    out = []
    for obj in (business(), event(tourney)):
        if obj:
            text = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            out.append('<script type="application/ld+json">' + text + "</script>")
    return "\n".join(out)


def write_sitemap(root):
    """sitemap.xml at the site root, every page dated today (Manila time)."""
    today = dt.datetime.now(MANILA).date().isoformat()
    urls = "".join("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (SITE, p, today) for p in PAGES)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8").write(xml)
