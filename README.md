# GitHub Notebook Stats

Add handwritten streak and language cards to your GitHub profile. They update daily and switch between light and dark themes.

**No personal token needed for public stats.** GitHub Actions provides a built-in token, and the action uses your repository owner’s username.

<picture>
  <source media="(max-width: 560px) and (prefers-color-scheme:dark)" srcset="examples/Ruhannn/stats-mobile-dark.svg">
  <source media="(max-width: 560px)" srcset="examples/Ruhannn/stats-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="examples/Ruhannn/stats-dark.svg">
  <img src="examples/Ruhannn/stats-light.svg" width="100%" alt="Ruhannn’s total contributions, current streak and longest streak">
</picture>

<picture>
  <source media="(max-width: 560px) and (prefers-color-scheme:dark)" srcset="examples/Ruhannn/top-langs-mobile-dark.svg">
  <source media="(max-width: 560px)" srcset="examples/Ruhannn/top-langs-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="examples/Ruhannn/top-langs-dark.svg">
  <img src="examples/Ruhannn/top-langs-light.svg" width="100%" alt="Ruhannn’s top languages by code size">
</picture>

Example: [@Ruhannn](https://github.com/Ruhannn) · [Quick start](#quick-start) · [Options](#options)

## Quick start

### 1. Create one file

Open your [profile repository](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme). Its name matches your username, like [Ruhannn/Ruhannn](https://github.com/Ruhannn/Ruhannn).

Choose **Add file → Create new file**. Name it `.github/workflows/notebook.yml`, paste the workflow below, and commit to your default branch. **Keep `Ruhannn/github-notebook-stats@v1` as written.** It points to the action, not the profile it displays.

```yaml
name: Update notebook
on:
  push:
    paths: ['.github/workflows/notebook.yml']
  workflow_dispatch:
  schedule:
    - cron: '17 5 * * *'

permissions:
  contents: write

jobs:
  cards:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Ruhannn/github-notebook-stats@v1
      - name: Save cards
        run: |
          git config user.name 'github-actions[bot]'
          git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
          git add profile/{stats,top-langs}{,-mobile}-{light,dark}.svg
          git diff --cached --quiet && exit 0
          git commit -m 'Update notebook cards'
          git push
```

The first run starts when you commit the file. Check **Actions → Update notebook**. Once it finishes, you’ll see eight SVGs in `profile/`: light and dark versions of both cards for desktop and mobile.

### 2. Paste the cards into your README

Add this to your profile `README.md` and commit. Screens up to 560px wide get larger labels and wrapping badges. To show one card, keep its `<picture>` block.

Already using v1? Update the `git add` line above and run the workflow before adding the mobile sources.

Keep `prefers-color-scheme:dark` without a space in the mobile sources. Otherwise GitHub’s manual dark mode drops the width check and shows phone cards on desktop. Phone cards follow the device theme.

```html
<picture>
  <source media="(max-width: 560px) and (prefers-color-scheme:dark)" srcset="profile/stats-mobile-dark.svg">
  <source media="(max-width: 560px)" srcset="profile/stats-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="profile/stats-dark.svg">
  <img src="profile/stats-light.svg" width="100%" alt="GitHub contributions and streaks">
</picture>

<picture>
  <source media="(max-width: 560px) and (prefers-color-scheme:dark)" srcset="profile/top-langs-mobile-dark.svg">
  <source media="(max-width: 560px)" srcset="profile/top-langs-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="profile/top-langs-dark.svg">
  <img src="profile/top-langs-light.svg" width="100%" alt="Top languages by code size">
</picture>
```

The workflow checks for updates daily at 05:17 UTC and commits only changed cards. To refresh now, go to **Actions → Update notebook → Run workflow**.

## Options

Each bar segment and badge uses the language’s GitHub color, even when its rank changes. If GitHub has no color for a language, the action picks a consistent color from its name.

All inputs are optional. To hide a language, add `with:` under the action step:

```yaml
      - uses: Ruhannn/github-notebook-stats@v1
        with:
          hide: GLSL
```

| Input | Default | What it controls |
| --- | --- | --- |
| `username` | Repository owner | GitHub user to display. Set this explicitly in an organization repository. |
| `hide` | None | Comma-separated languages to exclude before ranking. Names are case-insensitive. |
| `output-dir` | `profile` | Folder inside the workspace. If you change it, update `git add` and the image paths too. |
| `token` | GitHub’s built-in token | Leave it out for public stats. Supply a read token to include private repositories. |

<details>
<summary>Optional: include private repositories</summary>

Create a [personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) with read access to the repositories you want to include. In your profile repository, open **Settings → Secrets and variables → Actions → New repository secret**. Save it as `PROFILE_STATS_TOKEN`, then use this step:

```yaml
      - uses: Ruhannn/github-notebook-stats@v1
        with:
          token: ${{ secrets.PROFILE_STATS_TOKEN }}
```

Never paste the token directly into the workflow. Anyone who can view your profile repository can see the resulting totals and language breakdown.

</details>

<details>
<summary>How are streaks and languages calculated?</summary>

- **Streaks** count consecutive days with contributions in GitHub’s contribution calendar. If you haven’t contributed today, a streak through yesterday still counts.
- **Languages** are ranked by bytes, not commits or time spent. The action considers the first 100 non-fork repositories owned by the user and visible to the token, with up to 10 languages per repository. Percentages are relative to the five largest languages left after exclusions.

</details>

<details>
<summary>Why aren’t my cards showing up?</summary>

- **No workflow run:** Check that the file is named `.github/workflows/notebook.yml` on the default branch and Actions is enabled. You can also start it manually from the **Actions** tab.
- **Save cards failed:** Check that the workflow has `contents: write` and that branch rules allow the workflow to push.
- **Broken images:** Open `profile/` in your repository. The folder and filenames must match the `src` and `srcset` paths in your README.

</details>
