# GitHub Notebook Stats

Show your contribution streak and top languages on your GitHub profile. This GitHub Action saves light and dark SVGs in your repository. **No personal token is needed for public data.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="examples/stats-dark.svg">
  <img src="examples/stats-light.svg" width="100%" alt="Sample contribution total, current streak and longest streak for octocat">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="examples/top-langs-dark.svg">
  <img src="examples/top-langs-light.svg" width="100%" alt="Sample language breakdown for octocat">
</picture>

## Add the cards to your profile

### 1. Create the workflow

In your [profile repository](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme) (`your-username/your-username`), save this as `.github/workflows/notebook.yml` on the default branch:

```yaml
name: Update notebook
on:
  workflow_dispatch:
  schedule:
    - cron: '17 5 * * *'

permissions:
  contents: write

jobs:
  cards:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Ruhannn/github-notebook-stats@v1
      - name: Save cards
        run: |
          git config user.name 'github-actions[bot]'
          git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
          git add profile/{stats,top-langs}-{light,dark}.svg
          git diff --cached --quiet && exit 0
          git commit -m 'Update notebook cards'
          git push
```

### 2. Generate your first cards

Open **Actions → Update notebook → Run workflow**. Select the default branch and click **Run workflow**. When the run finishes, look for four SVGs in `profile/`.

The workflow runs daily at 05:17 UTC. The action generates the files; the **Save cards** step commits them only when they change. If the push fails, check that your repository allows Actions to write to the default branch.

### 3. Display the cards

Paste this into your profile `README.md`. GitHub picks the light or dark version to match the reader’s theme. To show just one card, keep its `<picture>` block.

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="profile/stats-dark.svg">
  <img src="profile/stats-light.svg" width="100%" alt="GitHub contributions and streaks">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="profile/top-langs-dark.svg">
  <img src="profile/top-langs-light.svg" width="100%" alt="Top languages by code size">
</picture>
```

## Customize the cards

All inputs are optional. For example, to exclude two languages, replace the `Ruhannn/github-notebook-stats@v1` step with:

```yaml
      - uses: Ruhannn/github-notebook-stats@v1
        with:
          hide: 'HTML, CSS'
```

| Input | Default | What it controls |
| --- | --- | --- |
| `username` | Repository owner | GitHub user to display. Set this explicitly in an organization repository. |
| `hide` | None | Comma-separated languages to exclude before ranking. Names are case-insensitive. |
| `output-dir` | `profile` | Folder inside the workspace. If you change it, update `git add` and the image paths too. |
| `token` | `github.token` | Token used to read GitHub data. The workflow uses a separate checkout step to push changes. |

### Include private repositories

Create a [personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) with read access to the repositories you want to include. In your profile repository, open **Settings → Secrets and variables → Actions → New repository secret**. Save it as `PROFILE_STATS_TOKEN`, then use this step:

```yaml
      - uses: Ruhannn/github-notebook-stats@v1
        with:
          token: ${{ secrets.PROFILE_STATS_TOKEN }}
```

Never paste the token directly into the workflow. Anyone who can view your profile repository can see the resulting totals and language breakdown.

## What the numbers mean

- **Streaks** count consecutive days with contributions in GitHub’s contribution calendar. If you haven’t contributed today, a streak through yesterday still counts.
- **Languages** are ranked by bytes, not commits or time spent. The action considers the first 100 non-fork repositories owned by the user and visible to the token, with up to 10 languages per repository. Percentages are relative to the five largest languages left after exclusions.
