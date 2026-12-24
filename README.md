# Muse Number Three Plus Three Web

Web browser version. Two parts, failure domains separate:

- `shell/` hosted page: modes Muse, Surf Fed, Git-fed, Mail, Social;
  bottom tabs 3, 2, 1, 4, 5, 6, All Muses, Slide with switchable order;
  Refresh all; Ctrl+1 to 6; Ctrl+Shift+R.
- `companion/` local program on the user's PC, Python stdlib only:
  holds 6 separate Muse sessions, one browser profile folder per Muse,
  status, sleep, refresh on 127.0.0.1:4317. Everyone runs their own copy.

Honest prototype limit: a plain web page cannot hold 6 separate logins
or force Muse pages to frame. The companion owns sessions; until login
isolation and connector popups are proven on Windows, this is a prototype,
not a replacement for the original or Lite.

Parity law (Git-FED, 2026-12-24): important edits add to the original
heavier version only, except lightweight edits. Lite only edit or remove.
Always publish.
