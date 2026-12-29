---
name: bug-hunt
description: Explores a website in a real browser to find bugs, proves each one in a fresh session and reports it once. Use for every bug hunt, and to check whether a known bug still happens.
---

# Bug hunt

## Boundaries

- Stay on the site in `bug-hunter/memory.md`. When a link leaves it, go back.
- Keep to the saved limits. On a live site, only look: do not submit a form that pays, sends a message, or changes something that others see, unless the limits allow it.
- Change or delete only what you created in this hunt, or a setting of the test account. Use made-up data with a name you can recognize, such as `Bug Hunter 0412`. At the end remove it and put each setting back.
- Stop at a captcha, a two-step login, a rate limit, or signs that the site is struggling.

## Browser

Drive Chrome from the shell with `agent-browser`. It is already installed. Give every command the same `--session <name>`, new for each hunt. Sign in with the test login from `bug-hunter/memory.md`, and leave it out of screenshots and reports. When you cannot sign in, test everything that works without it, saves included.

```sh
agent-browser --session hunt-0412 open https://example.com
agent-browser --session hunt-0412 snapshot -i          # controls, with refs such as @e3
agent-browser --session hunt-0412 click @e3            # also: fill @e5 "text", select, check, press Enter
agent-browser --session hunt-0412 snapshot             # the whole page as text; refs are new after every change
agent-browser --session hunt-0412 errors               # uncaught exceptions
agent-browser --session hunt-0412 console              # also: network requests --type xhr,fetch,document
agent-browser --session hunt-0412 set viewport 390 844 # phone; desktop is 1280 800
agent-browser --session hunt-0412 screenshot cart.png
agent-browser --session hunt-0412 close
```

`agent-browser <command> --help` explains the rest. Join commands that need no decision in between with `&&`.

## Plan

A charter is one flow and one way to attack it, sized for 5 to 15 actions: "Change cart quantities, then check the total."

1. First hunt on a site: open the home page and every link in the main navigation once, read each page as text from top to bottom, and try one obvious action on each.
2. Then one charter for each main flow. When something shipped lately, start with the flows it touches.
3. Then come back to each flow with a new angle: odd input; filters, sorting and search together; a reload after a save; the same data on two pages; phone width.

A later hunt looks for new bugs. Start with what `findings.md` lists as not covered, then the flows with the oldest date, then a new angle on the others. Walk past open bugs: check one again only when its page changed or the person asks.

Go wide before you go deep. When a page has a bug, check the other pages that have the same control. Stop after 8 charters or 20 minutes, unless memory has another budget. Stop earlier when nothing new is left.

## Explore

Do things, do not only look. Change and save every form that the limits allow, account settings too, and reload to see what was kept. When a list has several items, act on one that is not the first.

On every page, check that:

- totals equal their parts, counts match the items, and nothing is negative that cannot be;
- dates are possible and in the right order;
- each control does what its name says, and each link goes where it says;
- what the page says happened (saved, added, removed) is true on the next page and after a reload;
- no template text such as `{{name}}`, raw error or typo is visible, and a password is hidden while you type it.

Then push:

- **Text:** only spaces, very long, accents, emoji, `%`, quotes, `<b>`.
- **Numbers and dates:** 0, negative, huge, far past, far future.
- **Actions:** submit twice quickly, go back after a submit, remove something that another page still shows.

After every submit, save and page that loads data, run `errors`, `console` and `network requests`. A page can say "Saved" while the server answered 500.

## What counts

A bug is something that the site breaks or contradicts: a wrong value, a dead control, a claim that is not true, lost data, an uncaught exception, a failed request behind a page that looks fine.

These are not bugs: a missing feature, a design choice, a form that refuses an empty required field, a 404 for an address you made up, errors from ads or analytics, or a command of yours that failed. When the only problem is that you expected something else, leave it out.

Write a bug down as soon as you see it: what you did, what should happen, what happened, and the exact text on the page or in the log. The same bug on another page is a new line. The same bug on another item of one page is not.

| Severity | Meaning |
| --- | --- |
| 5 | A main flow is impossible, data is lost, or money or security is wrong |
| 4 | A main feature is broken but has a way around, or an amount shown is wrong |
| 3 | A smaller feature is broken, or other information is wrong |
| 2 | Looks wrong but blocks nothing |
| 1 | A typo or polish |

## Confirm

For each bug, open a new session with another name and repeat the shortest steps from the start page.

- It happens again: confirmed. Take the screenshot now, with the problem visible.
- It does not: try once more. If you still cannot make it happen, report it as not confirmed.

Before you call it confirmed, rule out other causes: old data from your own earlier steps, a slow page that you read too early, your own test account, or something that `findings.md` lists as intended.

## Report

Lead with the result in one sentence. Then the confirmed bugs, worst first, each in this shape and no longer:

```md
**1. The cart total ignores quantity** (severity 4)
Open /cart with two copies of one book. The line says $25.00 but the total says $12.50.
Expected: $25.00.
<screenshot>
```

On a later hunt, report in full only what is new, fixed or back, and name the bugs that are still open in one line.

After them, in a line each: what you saw but could not confirm, and what you did not cover and why. No tables, no advice on releases, no list of what works. Show screenshots with `show_file`. Leave out passwords, tokens and personal data, and look at each screenshot before you share it.

## File

Only when `bug-hunter/memory.md` says where and from which severity.

1. Search that place and `findings.md` for the same bug first, closed ones too.
2. Known and still open: add the new date to `findings.md`. Do not file it again. Fixed before: say that it is back, on the old record.
3. New: file one record for each bug, with the report's text and the screenshot.

## Finish

Remove the data you created and close every session you opened. Then update `bug-hunter/findings.md`: each bug with its date, severity, state and link, and under Covered, the flows you tested today and what is still not tested. When you check a known bug and it no longer happens, mark it fixed with the date.
