---
tags: [decision, conventions, releases, site, grocerytracker]
created: 2026-12-23
updated: 2026-12-23
status: active
supersedes:
---
# 0019: GroceryTracker leaves for a private repository

**Context.** GroceryTracker grew up here (`Applications/GroceryTracker/`) and was published: MIT,
multi-arch images on GHCR, a release with a Compose file, install guides on the site. In practice one
household uses it, on its own network. Its deployment docs and their changes would increasingly
describe that network, which doesn't belong in a public repository. Since 2026-11-03 every application
gets a repository of its own anyway ([[0018-launchheim-own-repository]] did the same for LaunchHeim).

**Decision.**
- GroceryTracker moved to a private repository on 2026-12-23, with its history (rewritten so the app
  sits at the root, as in 0018). Its work, notes and decisions continue there.
- It is no longer published. `Applications/GroceryTracker/`, its image workflow and its parts of the
  site are removed here. The download page keeps a short section saying so, because old links point to
  `download.html#grocerytracker`.
- What it published stays: the `grocerytracker-v*` tags and releases, and the GHCR images. They are
  MIT and others may run them; they get no updates.
- The site keeps the Kode Mono font as its own copy in `site/src/fonts/`, which also serves
  `Scripts/text_logo.py`.

**Alternatives.**
- *A public repository of its own, like LaunchHeim:* keeps it open, but the deployment docs are the
  part that changes most, and they would stay public.
- *Keep it here and move only the deployment docs out:* splits one app over two repositories, against
  the one-repository rule.

**Consequences.**
- Anyone running the published images keeps a working app with no further updates, and the site no
  longer offers it.
- The notes in `archive/` ([[grocerytracker]], [[raspberry-pi-homelab]]) and decisions 0001 to 0004,
  0007 and 0008 describe it as it was here; the private repository carries copies.

Related: [[0007-per-app-releases-and-prebuilt-images]], [[app-site]], [[grocerytracker]]
