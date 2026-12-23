# My MonoRepo

This is my learning repository. Since 2025 it has held my configurations, scripts and whatever I am
trying to understand at the moment. That's what it is, and that's what it will stay.

Some of what started here as practice grew into applications that work well enough for anyone to use.
They are free, MIT-licensed and released properly, but they still live here next to the experiments,
because building them is how I learn.

**Looking for the apps? Go to the website: [codeisnotevil.github.io/MyMonoRepo](https://codeisnotevil.github.io/MyMonoRepo/)**.
It has the downloads, step-by-step install guides and what changed in each version, and you don't need
a GitHub account or any GitHub knowledge to use it.

## Applications

| App | What it is | Get it |
|---|---|---|
| [LaunchHeim](https://github.com/CodeIsNotEvil/LaunchHeim) | A Valheim mod launcher. Every modpack lives in its own instance with its own BepInEx, and the game install stays vanilla. .NET with a Qt Quick UI, for Linux and Windows. It has its own repository since 2026-11-06; its history up to 0.7.1 is still here. | [Download and guide](https://codeisnotevil.github.io/LaunchHeim/download.html) |

Each app's README explains how it is built and why it works the way it does.

GroceryTracker, the household grocery spending tracker, grew up here too. Since 2026-12-23 it is a
private app and no longer published; its history up to then, its releases and images stay here.

## Everything else

| Folder | What's in it |
|---|---|
| [`Configurations/`](Configurations) | My dotfiles and setups: Nushell and terminal tools, Steam launch options, Docker Compose snippets, and Kubernetes and Helm experiments. |
| [`Scripts/`](Scripts) | Small tools: the logo and font generators behind the apps' look, the changelog reader the releases use, and an old .NET project scaffolder. |
| [`Assets/`](Assets) | Shared logos. |
| [`site/`](site) | The source of the [website](https://codeisnotevil.github.io/MyMonoRepo/). |
| `.claude/second-brain/` | Notes on why things are the way they are: decisions, gotchas and a journal. |

Things I've tried and moved on from stay in the history. ShoppingManager, for example, was the first
attempt at what became GroceryTracker.

## How this repo works

It's a personal repo, so it follows my habits, not a team's:

- **`main` is where work lands.** It's protected, so its history is never rewritten or force-pushed,
  but it moves with whatever I'm learning at the moment. Don't build on a random commit; use the
  releases.
- **Releases were per app.** A tag like `grocerytracker-v0.2.0` built and
  published that app, and each app kept a `CHANGELOG.md`. Only tagged releases are meant for use.

## License

GroceryTracker's history here is MIT-licensed (the `LICENSE` in `Applications/GroceryTracker/` up to
2026-12-23, and in each of its releases). Everything else here is my personal setup, shared as it is.
