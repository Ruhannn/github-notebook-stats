"""GitHub GraphQL access shared by both profile cards."""

import json
import os
import subprocess
from urllib.request import Request, urlopen


class GitHub:
    def __init__(self):
        self.login = os.getenv('PROFILE_USERNAME') or os.getenv('GITHUB_REPOSITORY_OWNER')
        if not self.login:
            self.login = subprocess.check_output(['gh', 'api', 'user', '--jq', '.login'], text=True).strip()
        self.token = os.getenv('GITHUB_TOKEN') or subprocess.check_output(
            ['gh', 'auth', 'token', '--hostname', 'github.com'], text=True
        ).strip()

    def user(self, query, **variables):
        variables['login'] = self.login
        request = Request(
            'https://api.github.com/graphql',
            data=json.dumps({'query': query, 'variables': variables}).encode(),
            headers={
                'Authorization': f'Bearer {self.token}',
                'Content-Type': 'application/json',
            },
        )
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        if result.get('errors'):
            raise RuntimeError('; '.join(error['message'] for error in result['errors']))
        return result['data']['user']
