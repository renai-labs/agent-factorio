"""Turn one session's PostHog events and console logs into a short timeline, one line per thing that happened.

Input on stdin, JSON:
  {"started": "<ISO time the recording started, optional>",
   "columns": [...], "results": [[...], ...],   # execute-sql rows of the events query in SKILL.md, as returned
   "console": [{"timestamp": "...", "level": "error", "message": "..."}, ...]}   # optional, console-logs-list output

Output: lines such as `  14.5s  clicked button "Pay now" (#pay) on /checkout`, seconds from the start. Pageleaves and
repeated identical lines within a second collapse; long text is cut. The wording follows Sentry's replay summary log
(getsentry/sentry, replays/usecases/summarize.py): what the user did and what the product answered, nothing else.
"""
import json
import re
import sys
from datetime import datetime
from urllib.parse import urlparse

MAX_TEXT = 80
MAX_LINES = 400


def when(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return value / 1000 if value > 1e11 else value
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()


def cut(text):
    text = " ".join(str(text or "").split())
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 1] + "…"


def path_of(url):
    if not url:
        return ""
    parsed = urlparse(str(url))
    return parsed.path or "/"


def element(chain):
    """The clicked element of an autocapture elements_chain: its tag, text and id or label."""
    if not chain:
        return ""
    first = str(chain).split(";")[0]
    tag = re.match(r"^([a-zA-Z0-9_-]+)", first)
    text = re.search(r'(?:^|[:;"])text="((?:[^"\\]|\\.)*)"', first)
    ident = re.search(r'attr__id="((?:[^"\\]|\\.)*)"', first)
    label = re.search(r'attr__aria-label="((?:[^"\\]|\\.)*)"', first)
    href = re.search(r'href="((?:[^"\\]|\\.)*)"', first)
    out = tag.group(1) if tag else "element"
    if text and text.group(1).strip():
        out += f' "{cut(text.group(1))}"'
    elif label:
        out += f' "{cut(label.group(1))}"'
    if ident:
        out += f" (#{ident.group(1)})"
    elif href:
        out += f" (to {path_of(href.group(1)) or href.group(1)})"
    return out


def listed(value):
    if value is None:
        return []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return [value]
    return value if isinstance(value, list) else [value]


def describe(row):
    event, where = row.get("event"), path_of(row.get("url"))
    on = f" on {where}" if where else ""
    target = element(row.get("chain"))
    if event == "$pageview":
        title = cut(row.get("title")) if row.get("title") else ""
        return f"opened {where or row.get('url') or 'a page'}" + (f' (page title "{title}")' if title else "")
    if event == "$pageleave":
        return None
    if event == "$rageclick":
        return f"rage-clicked {target or 'the page'}{on}"
    if event == "$dead_click":
        return f"clicked {target or 'the page'}{on} and nothing changed (dead click)"
    if event == "$autocapture":
        kind = row.get("event_type") or "click"
        verb = {"click": "clicked", "change": "changed", "submit": "submitted"}.get(kind, kind)
        return f"{verb} {target or 'an element'}{on}"
    if event == "$exception":
        types, values = listed(row.get("exception_types")), listed(row.get("exception_values"))
        named = "; ".join(f"{t}: {cut(v)}" for t, v in zip(types or ["Error"], values or [""]))
        return f"error in the page's code (not necessarily shown to the user): {named}{on}"
    if event and not event.startswith("$"):
        return f"event {cut(event)}{on}"
    return None


def main():
    data = json.load(sys.stdin)
    columns = data.get("columns") or []
    rows = [dict(zip(columns, values)) for values in data.get("results") or []]
    items = [(when(row.get("timestamp")), describe(row)) for row in rows]
    for log in data.get("console") or []:
        level = str(log.get("level") or "log").lower()
        if level in ("error", "warn", "warning"):
            items.append((when(log.get("timestamp")), f"console {'error' if level == 'error' else 'warning'}: {cut(log.get('message'))}"))
    items = sorted((t, text) for t, text in items if t is not None and text)
    if not items:
        print("(no events)")
        return
    start = when(data.get("started")) or items[0][0]
    lines, last = [], None
    for t, text in items:
        if last and last[1] == text and t - last[0] < 1:
            continue
        lines.append(f"{max(t - start, 0):7.1f}s  {text}")
        last = (t, text)
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES] + [f"… {len(lines) - MAX_LINES} more lines cut"]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
