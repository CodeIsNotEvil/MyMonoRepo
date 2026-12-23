# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository layout

A personal monorepo of configs, scripts and learning projects. `main` is protected by the `protect-main` ruleset: no force pushes and no deletion, so its history is never rewritten.

- GroceryTracker, the grocery spending tracker, lived in `Applications/GroceryTracker/` until 2026-12-23. It moved to a private repository and is no longer published (decision 0019). Its `grocerytracker-v*` tags, releases and GHCR images stay here, unchanged; don't add to them.
- LaunchHeim, the Valheim mod launcher, lived in `Applications/LaunchHeim/` until 2026-11-06 and is now in its own repository, CodeIsNotEvil/LaunchHeim, with its history, site and second-brain notes (decision 0018). Work on it happens there. Its releases up to 0.7.1 and their `launchheim-v*` tags stay here, because installed copies up to 0.7.1 look for updates in this repository's releases.
- `site/` — the GitHub Pages site (app promotion, downloads, install guides, Ko-fi), built by `site/build.py` and deployed by `.github/workflows/site.yml`. Its README explains the templating. LaunchHeim's parts only point to its own site now, and `privacy.html` forwards there.
- Releases were per app, by tag prefix (`grocerytracker-v*`, `launchheim-v*`, decision 0007). No app is released from here any more; don't create or push release tags unless the owner asks.
- `Configurations/` — dotfiles and infra snippets (Nushell, Keycloak compose, Kubernetes/Helm). The `Helm/ShoppingManager` chart is left over from ShoppingManager, which GroceryTracker replaced.
- `Scripts/dotnet_project.sh` — the scaffolding script that generated the ShoppingManager layout (Api/Application/Domain/Infrastructure/UI + xUnit/bUnit test projects). Its paths are hardcoded to `~/Repositories/MyMonoRepo`.
- `Applications/PlayGround/` is gitignored scratch space.

Style comes from the root `.editorconfig`: 2-space indentation. Existing C# uses file-scoped namespaces and primary constructors, even though `.editorconfig` says block-scoped namespaces. Match the code.

Build file-system paths with the platform's path API, never by joining strings with `/` or `\`: `Path.Combine` (or `Path.Join`) in C#, `File(parent, child)` or `resolve` in Kotlin, `Join-Path` in PowerShell, `pathlib` in Python. Code that also runs on Windows breaks there with hand-built paths and expected values in tests (LaunchHeim learned this). Forward slashes stay only where a format defines them: zip entry names and URLs.

Every .NET application and library in the repo uses the root namespace `CINE` (`CINE.MyApp.Domain`, not `MyApp.Domain`). Each app sets it once in its own `Directory.Build.props` with `<RootNamespace>CINE.$(MSBuildProjectName)</RootNamespace>`. Project and assembly names stay unprefixed. The file lives inside the app directory because that directory is the container build context, and every Dockerfile has to `COPY Directory.Build.props ./`. Without it, Razor components compile into the wrong namespace.

Comments explain *why* a decision was made, and there are many of them. Keep that density when you edit.

## Git workflow for Claude

The owner commits straight to `main`, but Claude doesn't. Every change goes through a pull request so the owner can review it:

1. Start each request on a new branch cut from an up-to-date `main`. Give it a short, descriptive kebab-case name such as `compose-podman-image-names`, with no `claude/` prefix. Don't commit to `main` or push to it.
2. Make small, focused commits on that branch.
3. Push the branch, then open a pull request against `main` with `gh pr create`, saying what changed and why.
4. Don't merge the PR yourself. The owner reviews and merges it. Push review follow-ups to the same branch.

## Containers: Docker and Podman

The owner's CachyOS machine runs **Podman** (rootless) with no Docker daemon. Every compose file and Dockerfile must work unchanged under both `docker compose` and `podman compose`:

- Use only features from the Compose spec. Leave out Docker-only extensions and don't depend on `/var/run/docker.sock`.
- Use fully qualified image names (`docker.io/library/postgres:16-alpine`, not `postgres:16-alpine`). Podman may prompt for or reject short names, depending on `registries.conf`.
- Rootless Podman can't bind host ports below 1024 by default. Publish high host ports (such as `8080:80`) or make them configurable.
- Use named volumes, or bind mounts that work without SELinux relabeling. Don't assume the container runs as root on the host.
- Document and run commands as `podman compose ...`, never a bare `docker-compose` (`.claude/second-brain/resources/podman-compose.md`).

## Second brain

`.claude/second-brain/` is a Markdown knowledge base (Obsidian-compatible, PARA layout plus ADR-style `decisions/`). It records why decisions were made, open questions and gotchas. Start at its `index.md` before non-trivial work. When a session settles a design question or turns up a gotcha, update the relevant note and append to `journal/YYYY-MM-DD.md`. Its `README.md` has the conventions.
