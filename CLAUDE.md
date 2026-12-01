# Abri Korte website: working notes for Claude

This repo is RJ's website for Abri Korte, one covered pickleball and badminton court at 724 Upper Tugbongan, Consolacion, Cebu. It is open 24 hours, with quiet hours from 10 PM to 5 AM. `README.md` explains the pages and builds. This file holds what to know before changing anything: where things live, RJ's standing rules, the brand, and the routines that keep coming back.

## Where things live

- Live site: https://abrikorte.com. www.abrikorte.com and https://abri-korte.vercel.app both redirect to it (308, set in the Vercel project's Domains settings), so old links still work and Google only sees one address. Vercel deploys `main` on every push. Check a deploy with `curl -s https://api.github.com/repos/rayjustin123/ABRI-Korte/commits/<sha>/status` and wait for "success". Run that check in its own command, not in the same one as the commit.
- Booking page, the landing page at the site root: `index.html`, built by `src/build.py` from `src/template.html`, `src/rows.txt` (taken slots) and `src/tourney.json`. Tabs open with `#book`, `#tournament`, `#rates` and `#info`; `#standings` opens the tournament's Standings tab and `#present` its projector board.
- Home page: `home/index.html` with `home/player.jpg` and `home/player-depth.png`, built by `src/home/build_home.py` from `src/home/`. Its registration deadline comes from `src/tourney.json`.
- Rally photos: `rally/` at the site root (name.jpg and a half-size name-s.jpg), used by the results on both pages. Made by `tools/site/rally_photos.py` from RJ's Drive photos (the crop boxes are in the script).
- Search: `src/seo.py` adds structured data to both pages (the court as a SportsActivityLocation, plus the tournament as a SportsEvent while it is still coming up) and rewrites `sitemap.xml` at the site root whenever either page is rebuilt. `robots.txt` points crawlers to the sitemap. `analytics()` there adds Tag Manager, Google Analytics and the tracker to the head of the live-site builds only, and `gtm_noscript()` goes right after `<body>` (see How tracking works); the page tests stub them so they send no visits. The booking page title is set in `TITLE` in `src/build.py`.
- `tools/`: page tests, the point-cloud player, and the Reel and post renderers. See `tools/README.md`. Not part of the site. `.vercelignore` also keeps `src/`, `README.md` and `CLAUDE.md` off the live site.
- Outside the repo, in RJ's accounts (he signs in himself):
  - Bookings: the Google Sheet "ABRI KORTE Reservation Schedule", Reservations tab, bookings from row 7.
  - Tournament: the tournament app, a Claude artifact in RJ's account (built as the Abri Korte Pickleball Invitational app). Its database has `event` (doc `config`), `teams`, `draws`, `matches` and `scores`. It still holds the old Invitational setup (two days, Beginners and Novice, four categories); it has not been switched to the Friendly Rally yet.
  - Messenger (every Book button opens it with the booking typed in): m.me/61593743265058. Facebook: ABRIKorteCebu. Instagram: @abri.korte (the account with the posts, crossposted from the Facebook page; @abrikorte is a separate empty account, so don't link to it).
  - Domain: abrikorte.com, registered at Hostinger on November 3, 2026 for one year. Its DNS at Hostinger points to Vercel: an A record for `@` and a CNAME for `www`, with the values shown in the Vercel project's Domains settings.
  - Google Search Console: abrikorte.com is a Domain property in RJ's Google account, verified on November 5, 2026 by a `google-site-verification` TXT record on `@` at Hostinger (keep that record or verification is lost). `https://abrikorte.com/sitemap.xml` is submitted there, and indexing was requested for `/` and `/home/`. URL Inspection there shows whether a page is on Google.
  - Google Analytics: account "Abri Korte" in RJ's Google account (created December 1, 2026), property "abrikorte.com" (Philippine time, pesos), web stream https://abrikorte.com, Measurement ID `G-QF5734CMTE` (`GA_ID` in `src/seo.py`). Enhanced measurement counts taps on the Messenger Book links as outbound clicks. Search Console is linked to it (Admin, Product links, Search Console links), so its search queries show in Analytics under Reports, Search Console. Data is kept 14 months. Admin, Custom definitions has 17 custom dimensions (Booking date, Booking weekday, Element text, Lead type, Link type, Method, Page type, Rate band, Rental item, Scroll percent, Section, Start time, Tab, Theme as a user dimension, UI action, Web vital, Web vital rating) and 3 custom metrics (Court hours, Days ahead, Web vital value), named after the tracker's event parameters. The ready-made "Internal Traffic" data filter (traffic_type = internal) is left in Testing; switching it to Active drops those visits for good, so that is RJ's call.
  - Google Tag Manager: account "Abri Korte", web container "abrikorte.com", `GTM-5FH7TFZ2` (`GTM_ID` in `src/seo.py`). Its only tag is "Microsoft Clarity" (the community template "Microsoft Clarity - Official", project id `zm8t6j0ra3`) on all pages. Never add a Google tag for `G-QF5734CMTE` there: Analytics already runs from the page code, so every visit would count twice. Changes go live only when a new container version is published.
  - Microsoft Clarity: project "Abri Korte" in RJ's Microsoft account, site https://abrikorte.com, id `zm8t6j0ra3` (`CLARITY_ID` in `src/seo.py`), loaded by Tag Manager. Heatmaps, recordings and the Dashboard are there; recordings can be filtered by the custom tags `page_type` and `traffic` and by the tracker's Clarity events.

## RJ's standing rules

- No em dashes in anything written: site copy, captions, posts, messages. `src/build.py` refuses a page that has one.
- No guest names or contact details on the site or in this repo. `src/rows.txt` holds date, start, end and status only.
- Tournament: only confirmed teams' names go public. Never contacts, playing history, notes or payment details.
- Keep the GCash number off public pages.
- Captions for the court come in English and Bisaya. No emojis in tournament captions.
- Commit as RJ Mendoza, push to `main`, then confirm the Vercel deploy before saying it is live.

## Brand

- Colors: logo blue `#028FD6`, band blue `#016FA8`, charcoal `#1B242D`, cream `#F5F0EA`, tournament gold `#F2B233`, clay red `#A8442F`. Dark mode: band `#08131D`, optic yellow `#DDEB3F`.
- Type: Poppins for headings, Barlow for body text, Barlow Condensed for small caps buttons. Poppins and Barlow have no peso sign, so ₱ comes from Noto Sans, loaded for that one character.
- Headings are lockups like the logo: a heavier word (Poppins 500) on top, then a light (300), widely spaced word fitted to the same width, a gold rule and a small spaced tag. `fitLockups()` in `src/home/app.js` does the fitting.
- Logo: an A-frame mark with a clay bar across its base, ABRI over KORTE, a gold rule, then PICKLEBALL · BADMINTON. RJ has the blue, night, transparent and black versions as files. `tools/social/assets/` has a cream logo and the A mark.
- "Abri" means shelter in French and open in Cebuano, so: a covered court that is open 24 hours.

## Routines

### Sync the booking page with the sheet

1. In the browser, signed in as RJ, open the sheet (Google Drive search for "Reservation Schedule" finds it; the Sheets home search does not). Read the Reservations tab as CSV by fetching `gviz/tq?tqx=out:csv&sheet=Reservations` on the same spreadsheet URL from inside the sheet page. In that CSV the sheet title is merged into the first header cell, so the columns are: 0 date (YYYY-MM-DD), 3 Start, 4 End, 6 Guest name, 19 Status. Pick out only date, start, end and status in the page's script, so names never leave the sheet.
2. Write `src/rows.txt`, one taken slot per line: `2026-10-31|7:00 PM|11:00 PM|Confirmed`, from the start of the current week onward. Never copy names. Confirmed, Pending, Completed, Unpaid and blank statuses block a slot; Cancelled and No-show don't. A slot that runs past midnight ends the next day.
3. `python3 src/build.py src/rows.txt --site . --url https://abrikorte.com/`, check the page, commit, push, confirm the deploy.

### Add bookings to the sheet

Only when RJ asks, with the details he gives. In Google Sheets through the browser: jump to the cell with the Name box, then for each cell press Return, type the value and press Return again, since typing only sticks in edit mode. Keep each batch of browser actions to 25 or fewer.

### Refresh the tournament data

**Do not run this until the tournament app is switched to the Friendly Rally.** The app still holds the old Invitational config, and `src/tourney.json` is now edited by hand for the rally (one day, Nov 22, one Beginners division `bd` of up to 16 teams, prizes [5000, 3000, 1000] cash + [5, 4, 3] court hours, plus the hand-added `blurb` and `solo` fields that the app does not have). Running `make_tourney.py` now would put the Invitational back on the site. Until then, edit `src/tourney.json` directly (confirmed teams go in `teams` with `cat: "bd"`), then rebuild both pages as in step 3.

1. Export the tournament app's database (`event/config`, `teams`, `draws`, `matches`, `scores`) to a folder with the artifact data tool.
2. `python3 src/make_tourney.py <folder> src/tourney.json`
3. Rebuild both pages: `python3 tools/site/rebuild_booking.py --tourney` (keeps the schedule) and `python3 src/home/build_home.py --site-out home`.

### Change the home page

Edit `src/home/`, rebuild with `python3 src/home/build_home.py --site-out home`, and check it with `python3 tools/site/harness.py` on desktop and phone, light and dark. Both pages share one navigation: Home, Book, Tournament, Rates, Court Info. On phones it is a tab bar at the bottom.

### Change only the booking page template

`python3 tools/site/rebuild_booking.py` keeps the current schedule and its time stamp. Check with `tools/site/booking_flow.py` and `tools/site/booking_screens.py`.

## How the home page works

- One fixed WebGL canvas (three.js 0.149.0, Matter.js 0.19.0, GSAP 3.12.5 with ScrollTrigger, all from jsDelivr) paints each section's box with scissor viewports:
  - hero: pickleballs fall onto the ABRI KORTE letters. On phones the name spans the width, so balls that come to rest on it roll off and pile up above the tab bar.
  - court: the court surface settles, 4 posts go up on each side, then a gable roof comes down and two paddles rally. The near slope of the roof is see-through (0.22 light, 0.26 dark).
  - rentals: a paddle balancing a ball. Rates: a ball with a particle ring. Events: a turning paddle.
  - how booking works: a player rebuilt from points, from `player.jpg` and `player-depth.png` (red is depth, green is the outline). A new photo goes through `tools/point-cloud/`.
- Light by default, dark through the toggle, saved in localStorage `abri-theme` and shared with the booking page.
- Test hooks: `window.__abriDt`, `window.__abriHero.ff(seconds)`, `window.__abriCourt`, `window.__abriCloud`.

## How tracking works

RJ wants everything on the site tracked; it is his practice site for analytics.

- `src/track.js` is the tracker. `seo.analytics(page)` puts the Tag Manager snippet, gtag.js and the tracker in the head after `window.AK = {ga, page}` (page is `booking` or `home`), on the live-site builds only.
- `akTrack(name, params)` sends each event three ways: to Analytics through gtag, to the Tag Manager dataLayer as `{event: 'ak_<name>', ak: {...}}` (after an `{ak: null}` push, so old keys never carry over), and to Clarity as a custom event for generate_lead, contact, select_time, booking_copy and exception (a lead also upgrades the recording). Clarity arrives later through Tag Manager, so early Clarity calls wait in a queue.
- Recorded on both pages: `ui_click` for every tap on a link, button or switch (text, section, `data-act`, link type and address, never the `?text=` message), `scroll_depth` at 25, 50, 75, 90 and 100 percent (reset per booking tab), `section_view` for the home page sections, `theme_change` (and the theme user property), `text_copy`, `exception` (5 a page at most) and `web_vital` (LCP, FCP, CLS, INP, TTFB, sent when the page is hidden).
- An element with `data-lead` sends `generate_lead` with that lead type (`event` and `tournament` on the home page), or `contact` when the value is `contact` (the footer Messenger link).
- The booking page's own events are in the tracking block after `selectMsg()` in `src/template.html`: `tab_view` (tap, link or load), `select_day`, `change_week` (arrow or swipe), `select_time`, `select_length`, `add_rental`, `select_sport`, `late_night_toggle`, `generate_lead` (lead type `booking` with the day, start, hours, rentals, free hours and price as `value` in PHP, or `tournament` from Register), `booking_copy`, `messenger_reopen`, `booking_close` (with the stage reached), `booking_restart` and `name_field` (only that a name was typed).
- Never send what people type: no names, no message text. The name box and the message preview carry `data-clarity-mask="true"` so recordings hide them.
- `?internal` in the address marks that browser as staff (`traffic_type=internal` in Analytics, tag `traffic=internal` in Clarity) until `?internal=0`; scorer mode counts too. `?debug` shows that tab's events in Analytics, Admin, DebugView and logs them to the console as `[akTrack]`, until `?debug=0` or the tab closes.
- The Court Info tab (end of `vInfo()`) and the home page footer say the site uses Google Analytics and Microsoft Clarity with cookies, and the booking page line says the name is never sent to them. Keep those lines true when tracking changes.
- A new event needs nothing in Analytics to be counted, but a new parameter shows in reports only after it is added under Custom definitions.

## Recent history (October to December 2026)

- Home page redesigned in three rounds: logo-style headings, one shared navigation, the covered court with posts and a roof, both meanings of Abri, food and drinks at the court, and a ready-stance player in the point cloud.
- Booking page: past hours hidden, a Today chip, and weekly regulars through December 2026 (Wednesday 6 to 10 PM, Thursday 7 to 11 PM, Friday 8 PM to 12 AM, Saturday and Sunday 7 to 11 PM).
- November 10: the booking schedule became tappable hours, because the old merged blocks ("6:00 AM, 11 hrs") confused people. The heading reads "Book the court" with a 1-2-3 line (pick a day, tap a start time, send it on Messenger). Each day is a grid of hour buttons in Day and Night rate bands, late night (12 to 6 AM) folded into one row, taken hours greyed, and the tournament's closed hours as one banner. Tapping an hour opens the booking at that time; How long is a set of buttons with end times, and the 4 and 8 hour buttons show the 3+1 free hours. The schedule was synced from the sheet the same day.
- Tournament: the Invitational (Nov 21 and 22, Beginners and Novice) was replaced on November 5 by the first Abri Korte Friendly Rally: Sunday, November 22, 2026 only (moved from Saturday, November 21 on November 16), 8 AM first serve (moved from 7 AM on November 21; `start` in `src/tourney.json`, plus the countdown in `src/home/app.js` and the "8 AM start" line in `src/home/body.html`), beginners only, one division of up to 16 teams, solo or pair sign-ups, ₱400 per player. Prizes since November 11: 1st ₱5,000 + 5 court hours, 2nd ₱3,000 + 4 court hours, 3rd ₱1,000 + 3 court hours (first announced as ₱2,000 + 5, ₱1,000 + 4 and 3 hours). Prize hours never expire and can be sold to regulars with our help. Every player gets snacks and water. The free 1-hour court voucher for every team was dropped on November 11. Registration closes Saturday, November 21 (extended from November 18 on November 19; `config.regDeadline` in `src/tourney.json`) through https://abrikorte.com/#tournament (Register on Messenger). Saturday Nov 21 is open for bookings again, and the booking page blocks Sunday Nov 22 from 6 AM to 5 PM for the rally. At ₱400 per player with ₱2,000 for the umpire, these prizes only break even with all 16 teams.
- Social, October 29: a 12.5 second Reel of the new regulation net, and a Team Abri Korte photo post thanking sponsors WEBIK and Seamaster Food Products Co.
- November 16: the Register on Messenger message (regText in `src/template.html` and REG_TEXT in `src/home/build_home.py`, kept the same) asks for a team name (example: Team Mendoza), each player's name, and how long each player has played pickleball. The podium and racquet sports varsity questions were dropped the same day.
- November 17: 8 confirmed teams went on the site (in `teams` of `src/tourney.json`, ids t1 to t8), shuffled into 4 pools of 2 as the pools for now. A draw with `"locked": false` shows as pools with "Open spot" lines and a note that the final draw comes after registration closes, while the Register buttons stay up (`provPools()` in `src/template.html`). For the final draw, set `"locked": true` and add `matches` for `bd` built the same way as `buildMatches()` in the template, or the site keeps the planned 16-team schedule.
- November 3: abrikorte.com connected. Share links and canonical addresses on both pages use it, and the Reel and post templates show it.
- November 21: the Tournament tab got a third subtab, Standings (it replaced the hidden Results tab): each pool's table (W, L, points, +/-, a Semis badge once a pool is done) with its games, then the semifinals, bronze and final, and the podium once the final is in. `?edit` in the address turns on scorer mode in that browser (localStorage `ak-scorer`); scores typed there are saved only in that browser, in localStorage `ak-live:<rally dates>`, keyed by the two team ids and the meeting number (`bd|t2~t6|1`), or by the game for the knockout (`bd|sf1`, kept only while the same two teams are in it). Present opens the projector board (`vBoard()` in `src/template.html`, RJ's bracket picture adapted to pools then semis: pools down both sides, trophy, champion, final, semifinals, bronze and Up next in the middle). Semifinals stay seeded (best pool winner plays the 4th best). Copy scores gives the saved scores as JSON. To post results after the rally, turn them into `scores` in `src/tourney.json` by match id (the same pairing rule as `liveModel()`), once the draw is locked.
- November 22, just after midnight: the draw was locked with 14 teams, then unlocked again minutes later because RJ is still filling one more slot (`"locked": false`, `matches` emptied). To lock it, set `"locked": true` and make `matches.bd.list` by running the template's own `buildMatches()` in node on the pools. With 14 teams the pools are 4, 4, 3 and 3, 6 games per pool, 28 games from 8 AM to about 3:25 PM. While the draw is open after the sign-up deadline, the page says the final draw is set before the first serve. The same night Ralph (of Ralph and Noli) dropped out and Ralph and Noli (t13) was removed. Noli and Pryce swapped partners twice; on the morning of the rally it settled as Pryce and Levine (t4, Pool B) and Noli and Mac2 (t17, Pool C), for 15 teams. Once the draw is locked again, any pool change must rebuild `matches.bd.list` the same way.
- November 23: rally results posted. Champions Mark M. and Klever (t14), 2nd Marjo and Vracks (t16), 3rd Alfie and Kabatanya (t9, renamed from Mark and Kabatanya; Alfie played), and Jhon and Guy (t15) the other semifinalist, as RJ gave them and as the end-of-day whiteboard shows. They are in `results` in `src/tourney.json` with the photos and a gallery. With `results` set, the Tournament tab has Results (podium with photos, photos from the day) and Roster (the teams that signed up, no pools, since pairs and pools changed on the day), and `#standings` and `#present` open Results. The home page's tournament section shows the podium. The whiteboard (IMG_9312) has the real pools and records, which differ from the site's pools (for example Marjo and Vracks in Pool B, Mark and Klever listed in Pools B and D, Val and Ralph, John and Macmac, Mike and Rio/Yokyok); they are not on the site until RJ confirms the names.
- November 24: Nov 24 booked from 6 PM to 2 AM on the site (two bookings RJ gave in chat; not added to the sheet).
- December 1: Google Analytics set up and Search Console linked. Google Search Console's one "Not found (404)" page was `/hr</span></div></div>`, a piece of the booking page script that Googlebot read as a link; script strings now write `&#47;hr` instead of `/hr`. The 3 "Page with redirect" entries there are the http and www addresses and are expected. The same day Tag Manager, Microsoft Clarity and `src/track.js` went on both pages, with the custom definitions in Analytics and the privacy lines on both pages.
