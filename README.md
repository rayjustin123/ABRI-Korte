# Abri Korte Booking

Phone-first booking page for Abri Korte, the covered pickleball and badminton court at 724 Upper Tugbongan, Consolacion, Cebu.

Players pick a day, see which hours are open or taken, get the price right away (day and night rates, weekday and weekend, the 3+1 promo, paddle and ball rentals), and tap **Book on Messenger**. That opens the Abri Korte Messenger chat with the booking details filled in. The booking is confirmed when the page replies.

## How it works

- One static page (`index.html`). No server, no database, no build step for hosting.
- Taken times come from `src/rows.txt`, exported from the ABRI KORTE Reservation Schedule sheet: date, start, end and status only. No guest names or contact details are ever in this repo.
- Rates, promo, rentals, drinks and house rules are set in `make_data()` in `src/build.py`.

## Tournament

The **Tournament** tab shows the Abri Korte Friendly Rally: Sunday, November 22, 2026, beginners only, one division of up to 16 teams, solo or pair sign-ups, ₱400 per player. Prizes are ₱5,000 + 5 court hours, ₱3,000 + 4 court hours, and ₱1,000 + 3 court hours. The tab shows the prizes, entry and who can join, a Register on Messenger button, the run of show, the roster, and the standings (each pool's wins, losses, points and point difference, who goes through to the semifinals, then the semifinals, bronze match and final). Its data comes from `src/tourney.json`. For the rally that file is edited by hand: the tournament app (`src/make_tourney.py` builds the file from its saved data) still holds the old Invitational setup. Only confirmed teams' names are published. No contacts, playing history, notes or payment details.

Link straight to it with https://abrikorte.com/tournament. Every tab has its own address: https://abrikorte.com/book, /tournament, /rates and /info, and /tournament#standings opens the standings. Each one has its own title and share preview, so a link posted on Facebook shows the right page. Old links such as https://abrikorte.com/#tournament (the sign-up link on the rally post) still open the right tab and switch to the new address.

After the rally, `results` in `src/tourney.json` (podium team ids, the other semifinalist, photo names, a blurb, a thank-you and a gallery) switches the tab to Results and Roster: the podium with photos, the photos from the day, and the teams that signed up. `#standings` and `#present` then open the results too. The home page's tournament section shows the same podium instead of the sign-up (`<!--RESULTS-->` and `<!--SIGNUP-->` in `src/home/body.html`; `build_home.py` keeps one). The photos are in `rally/` at the site root, made with `tools/site/rally_photos.py`.

On the day, scores are typed in on the organizer's laptop: open https://abrikorte.com/?edit#standings once and that browser stays in scorer mode (a Turn off button ends it). Each game in the Standings tab then has two score boxes; type a score and press Enter to jump to the next box. Scores are saved in that browser only (localStorage), so everyone else sees the posted scores in `src/tourney.json` and nothing more. Present opens a full-screen board for a projector: the pools down both sides, the champion, final, semifinals and bronze match in the middle, and the next games with their score boxes. Scores opens every game for corrections, and Esc or Exit goes back. Copy scores copies them as text, for posting the results afterwards. The tournament's days show as closed from 6 AM to 5 PM on the booking schedule, taken from the days in `src/tourney.json`.

## Home page

The booking page stays the landing page at the site root. The home page lives at `/home/` (`home/index.html`): pickleballs falling onto the Abri Korte name, the covered court with two paddles rallying under the roof, rentals, rates and open hours, private group events, the Friendly Rally, how booking works (a player rebuilt from points of light) and how to find us. Light mode by default with a dark mode toggle. It loads three.js, Matter.js and GSAP from jsDelivr, and Poppins and Barlow from Google Fonts (plus Noto Sans for the peso sign only, since the other two have none).

Both pages share one navigation: Home, Book, Tournament, Rates and Court Info. On phones it sits in a bar at the bottom. Headings everywhere are set in Poppins like the logo, a heavier word followed by a lighter, spaced-out one.

`src/home/player.jpg` is the photo for the points in the booking section, and `src/home/player-depth.png` holds its depth (red channel) and the outline of the player (green channel). The outline and depth were made from the photo with a depth model and a person cutout, so if the photo changes, both files need to be made again.

The logo and the Home link on the booking page go to it, and every Book link on it goes back to the booking page.

Sources are in `src/home/`. After changing them, rebuild:

```
python3 src/home/build_home.py --site-out home
```

## Update the schedule

1. Refresh `src/rows.txt` from the Reservations tab, one taken slot per line:

   ```
   2026-10-31|7:00 PM|11:00 PM|Confirmed
   ```

   Cancelled and No-show rows are ignored. A slot that ends after midnight (9:00 PM to 1:00 AM) runs into the next day.

2. For the tournament, refresh `src/tourney.json` with `src/make_tourney.py` from the tournament app's saved data.

3. Rebuild the page (this writes `index.html` and the tab pages in `tabs/`):

   ```
   python3 src/build.py src/rows.txt --site . --url https://abrikorte.com/
   ```

4. Commit and push. Vercel or GitHub Pages redeploys on its own.

## Tracking

Both pages are tracked with three tools in RJ's own accounts:

- **Google Analytics** (property "abrikorte.com", `G-QF5734CMTE`): visits, where people come from, Google searches (Search Console is linked) and every event below. Custom definitions make the event details show in reports and Explorations.
- **Google Tag Manager** (`GTM-5FH7TFZ2`): loads Clarity, and gets every event in its dataLayer as `ak_<name>`, so new tags can be tried there without touching the pages. Analytics stays in the page code, so Tag Manager must never get a Google tag for the same ID.
- **Microsoft Clarity** (`zm8t6j0ra3`): heatmaps and session recordings. The name box and the message preview are masked.

The tracker is `src/track.js`, added by `src/seo.py` to the live-site builds only. It sends:

- `ui_click` for every tap on a link, button or switch: its text, section and link type (Messenger, Facebook, Instagram, Maps, internal or external). The Messenger message is never sent.
- `generate_lead` for Book on Messenger (with the day, start time, hours, rentals and price), Register and Plan an event, and `contact` for the footer Messenger link.
- Each step of booking: `select_day`, `change_week`, `select_time`, `select_length`, `add_rental`, `select_sport`, `late_night_toggle`, `booking_copy`, `messenger_reopen`, `booking_close` and `booking_restart`. `name_field` only says a name was typed, never the name.
- `tab_view`, `section_view`, `scroll_depth`, `theme_change`, `text_copy`, `exception` (script errors) and `web_vital` (page speed: LCP, FCP, CLS, INP and TTFB).

Open the site once with `?internal` at the end of the address (https://abrikorte.com/?internal) on your own phone and laptop to mark them as staff, and `?internal=0` to undo it. Marked visits don't show in Analytics Realtime; watch them with `?debug` in DebugView instead. `?debug` shows that tab's tracker events live in Analytics, Admin, DebugView; Tag Assistant (tagassistant.google.com) shows everything, page views included. The Court Info tab and the home page footer tell visitors the site uses Google Analytics and Microsoft Clarity with cookies.

## Tools and notes for Claude

`tools/` has the page tests, the point-cloud player maker and the Reel and post renderers (see `tools/README.md`). `CLAUDE.md` is the working guide Claude reads first: where things live, the standing rules, the brand and the usual routines.

## Deploy

- **Vercel:** New Project, import this repo, Framework Preset "Other", no build command, output directory left as the root. `vercel.json` serves the tab pages at /book, /tournament, /rates and /info.
- **GitHub Pages:** Settings, Pages, Deploy from a branch, `main`, `/ (root)`. GitHub Pages ignores `vercel.json`, so there only the `#rates` style links work.
- **Domain:** the site lives at https://abrikorte.com on Vercel, and www.abrikorte.com redirects to it. The domain's DNS (at Hostinger) has an A record for `@` and a CNAME for `www`, set to the values in the Vercel project's Domains settings.
