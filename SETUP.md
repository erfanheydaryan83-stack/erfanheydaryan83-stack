# Setup
1. Create a public repo named exactly like your GitHub username and upload everything here (including `.github`).
2. Edit `config.json`. Optionally add `avatar.png` (portrait on a black background works best).
3. Actions tab > "Update profile" > Run workflow. It then refreshes daily.

Local preview: `pip install pillow && python build.py` (uses sample numbers without `GH_TOKEN`), then open the files in `assets/`.

Customize: text, log, stack, projects, links in `config.json`; colors in `THEMES` in `build.py`; timing in the `css` string.

## Live sections
- `projects_mode: "auto"`: your pinned repos, or the latest pushed ones if nothing is pinned.
- `log_mode: "auto"`: your latest commits on the default branches of public repos.
- The timeline shows each repo from creation to last push (24 months, 8 repos).
- Set either mode to "manual" to use the lists in config.json.
- Refreshes about every 6 hours; run the workflow by hand for an immediate update.
- GitHub can disable schedules in public repos after 60 days without activity: re-enable in the Actions tab.
