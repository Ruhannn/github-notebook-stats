"""Rank languages by bytes using github-readme-stats v2's sampling limits."""

from collections import Counter


# Match upstream: include private repositories visible to the token.
REPOSITORIES = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def top_languages(github, hidden):
    excluded = {name.strip().casefold() for name in hidden}
    repos = github.user(REPOSITORIES)['repositories']['nodes']
    sizes = Counter()
    # Upstream prepends each repository's languages, which breaks size ties.
    for repo in reversed(repos):
        for edge in repo['languages']['edges']:
            language = edge['node']
            name = language['name']
            if name.casefold() not in excluded:
                sizes[name, language['color']] += edge['size']
    top = sizes.most_common(5)
    total = sum(size for _, size in top)
    return [(name, size / total, color) for (name, color), size in top if size]
