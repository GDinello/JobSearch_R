# Media Jobs Hamburg

A small phone web app (PWA) listing jobs in and around Hamburg: graphic & media design, web & UX, journalism, communication & PR, culture and social work. Each job has the date it was posted (or seen) and a link to the original posting.

- `jobs.json`: the data. Updates only change this file.
- `index.html`: the page. If it changes, bump `app-version` in its `<meta>` so the installed app reloads itself.
- `sw.js`: network-first service worker. Online it always shows the latest version; offline it shows the last saved one.

`jobs.json` fields: `cat` is `design`, `web`, `journalism`, `comms`, `culture` or `social`. `level` is `intern`, `trainee` (Volontariat), `junior`, `mid`, `senior` or `open` (not stated). `contract` is a list of `full`, `part`, `freelance`, `mini`, `student`, `intern`, `fixed`, `unknown`. `german` is `required`, `plus`, `no` or `unknown`; `english` is `required`, `plus` or `unknown`. `posted` is `YYYY-MM-DD`; `dateType` says whether it is exact (`posted`), worked out from "x days ago" (`approx`) or the day the listing was seen (`seen`). `pay` is optional (missing means not stated in the listing). `deadline` is optional; jobs past their deadline are hidden automatically.

`deadlines.ics` (calendar of application deadlines, with a reminder 3 days before) and `feed.xml` (RSS of the newest jobs) are built from `jobs.json` by `python3 tools/feeds.py`; run it after every data update.

## Notifications

- **In the app** (🔔 Notifications): each device chooses deadlines (favourites or all), new jobs and closed jobs. Settings stay on the device. `sw.js` checks `jobs.json` when the app opens and, where the browser allows periodic background sync (installed app on Android or desktop Chrome), about once a day. On iPhone/iPad the app must be added to the Home Screen first.
- **ntfy topics** (alerts with the app closed, no account): `.github/workflows/notify.yml` runs `tools/notify.py` on every `jobs.json` update (new jobs) and every morning at 07:17 UTC (deadlines in 7 and 1 days, jobs closed yesterday). Topics: `hhjobs-e1f682-new`, `hhjobs-e1f682-deadlines`, `hhjobs-e1f682-expired`.
- "Since your last visit" panel in the app, `deadlines.ics` calendar and `feed.xml` RSS (see above).
