"""Build deadlines.ics (calendar of application deadlines) and feed.xml (RSS of jobs) from jobs.json.
Run from the repo root after every update of jobs.json: python3 tools/feeds.py"""
import json, datetime, html
from email.utils import format_datetime

SITE = "https://gdinello.github.io/JobSearch_R/"
d = json.load(open("jobs.json", encoding="utf-8"))
jobs = d["jobs"]
today = datetime.date.fromisoformat(d["updated"])

def ics_text(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def fold(line):
    out, b = [], line.encode("utf-8")
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut].decode("utf-8")); b = b[cut:]
    out.append(b.decode("utf-8"))
    return "\r\n ".join(out)

stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//JobSearch_R//Media Jobs Hamburg//EN", "CALSCALE:GREGORIAN",
     "METHOD:PUBLISH", "X-WR-CALNAME:Hamburg job deadlines", "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
for j in sorted((j for j in jobs if j.get("deadline")), key=lambda j: j["deadline"]):
    day = datetime.date.fromisoformat(j["deadline"])
    if day < today:
        continue
    L += ["BEGIN:VEVENT", f"UID:{j['id']}@jobsearch-r", f"DTSTAMP:{stamp}",
          f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + datetime.timedelta(days=1):%Y%m%d}",
          fold("SUMMARY:" + ics_text(f"Deadline: {j['title']} ({j['org']})")),
          fold("DESCRIPTION:" + ics_text(f"{j.get('summary','')}\n{j['link']}")),
          fold("URL:" + j["link"]), "TRANSP:TRANSPARENT",
          "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-P3D", fold("DESCRIPTION:" + ics_text("Closes in 3 days: " + j["title"])), "END:VALARM",
          "END:VEVENT"]
L.append("END:VCALENDAR")
open("deadlines.ics", "w", encoding="utf-8", newline="").write("\r\n".join(L) + "\r\n")

def rfc822(s):
    return format_datetime(datetime.datetime.combine(datetime.date.fromisoformat(s), datetime.time(6, 0), datetime.timezone.utc))
items = sorted(jobs, key=lambda j: (j.get("added", j["posted"]), j["posted"]), reverse=True)[:60]
x = html.escape
R = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0"><channel>',
     "<title>Media jobs in Hamburg</title>", f"<link>{SITE}</link>",
     "<description>New design, web, journalism, communication, culture and social jobs in and around Hamburg.</description>",
     "<language>en</language>", f"<lastBuildDate>{rfc822(d['updated'])}</lastBuildDate>"]
for j in items:
    desc = f"{j['org']} · {j['place']}" + (f" · apply by {j['deadline']}" if j.get("deadline") else "") + (f". {j['summary']}" if j.get("summary") else "")
    R += ["<item>", f"<title>{x(j['title'])} — {x(j['org'])}</title>", f"<link>{x(j['link'])}</link>",
          f'<guid isPermaLink="false">{x(j["id"])}</guid>', f"<pubDate>{rfc822(j.get('added', j['posted']))}</pubDate>",
          f"<description>{x(desc)}</description>", "</item>"]
R.append("</channel></rss>")
open("feed.xml", "w", encoding="utf-8").write("\n".join(R) + "\n")
print("deadlines.ics and feed.xml written")
