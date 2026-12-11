"""Send Media Jobs Hamburg alerts to public ntfy topics (https://ntfy.sh, free, no account).

Run by .github/workflows/notify.yml:
  python tools/notify.py new OLD.json NEW.json   -> jobs added since OLD (after a list update)
  python tools/notify.py daily OLD.json NEW.json -> deadlines in 7 / 1 days, and jobs closed since OLD
Set DRY_RUN=1 to print instead of sending.
"""
import datetime as dt, json, os, sys, urllib.request

APP = "https://gdinello.github.io/JobSearch_R/"
TOPICS = {"new": "hhjobs-e1f682-new", "deadlines": "hhjobs-e1f682-deadlines", "expired": "hhjobs-e1f682-expired"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get("jobs", [])
    except (OSError, ValueError):
        return []


def day(s):
    return dt.date.fromisoformat(s)


def dtxt(s):
    d = day(s)
    return f"{d.day} {MON[d.month - 1]}"


def send(kind, title, lines, click=APP):
    body = "\n".join(lines[:8]) + ("\n…" if len(lines) > 8 else "")
    msg = {"topic": TOPICS[kind], "title": title, "message": body, "click": click, "tags": ["briefcase"]}
    if os.environ.get("DRY_RUN"):
        print(json.dumps(msg, ensure_ascii=False, indent=1))
        return
    req = urllib.request.Request("https://ntfy.sh/", data=json.dumps(msg).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        print(kind, r.status)


def main(mode, old_path, new_path, today=None):
    today = today or dt.date.today()
    old, new = load(old_path), load(new_path)
    active = [c for c in new if not c.get("deadline") or day(c["deadline"]) >= today]
    dl = lambda c: c.get("deadline") or "9999-12-31"
    if mode == "new":
        if not old:
            return  # no earlier list to compare with
        ids = {c["id"] for c in old}
        fresh = sorted((c for c in active if c["id"] not in ids), key=lambda c: (c["cat"], c["title"]))
        if fresh:
            t = "New job in Hamburg" if len(fresh) == 1 else f"{len(fresh)} new jobs in Hamburg"
            click = APP + "#j-" + fresh[0]["id"] if len(fresh) == 1 else APP
            send("new", t, [f"{c['title']} · {c['org']}" + (f" · apply by {dtxt(c['deadline'])}" if c.get("deadline") else "") for c in fresh], click)
    elif mode == "daily":
        due = sorted((c for c in active if c.get("deadline") and (day(c["deadline"]) - today).days in (7, 1)), key=dl)
        if due:
            def left(c):
                n = (day(c["deadline"]) - today).days
                return "closes tomorrow" if n == 1 else f"closes in {n} days"
            t = f"Deadline: {due[0]['title']}" if len(due) == 1 else f"{len(due)} deadlines coming up"
            send("deadlines", t, [f"{c['title']}: {left(c)} ({dtxt(c['deadline'])})" for c in due])
        # Closed since the last run: deadline was yesterday (old list covers jobs removed meanwhile)
        seen, gone = set(), []
        for c in new + old:
            if c["id"] in seen or not c.get("deadline"):
                continue
            seen.add(c["id"])
            if day(c["deadline"]) == today - dt.timedelta(days=1):
                gone.append(c)
        if gone:
            t = "Job closed" if len(gone) == 1 else f"{len(gone)} jobs have closed"
            send("expired", t, [f"{c['title']} closed on {dtxt(c['deadline'])}" for c in gone])


if __name__ == "__main__":
    main(*sys.argv[1:4])
