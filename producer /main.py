from fastapi import FastAPI, Query
import uvicorn
import requests
import os

PORT = int(os.environ.get("PORT", 9000))


app = FastAPI()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {'Authorization': f'token {GITHUB_TOKEN}'}

def fetch_repo_data(owner, repo):
    url = f'https://api.github.com/repos/{owner}/{repo}'
    return requests.get(url, headers=HEADERS).json()

def fetch_contributors(owner, repo):
    contributors = []
    page = 1
    per_page = 100

    while True:
        url = f'https://api.github.com/repos/{owner}/{repo}/contributors?per_page={per_page}&page={page}'
        res = requests.get(url, headers=HEADERS)

        if res.status_code != 200:
            print(f"Error fetching contributors (status {res.status_code})")
            break

        data = res.json()

        if not data:
            break

        contributors.extend(data)

        if len(data) < per_page or page > 5:
            break  # No more pages

        page += 1

    return contributors

def fetch_issues(owner, repo, max_pages=10):
    issues = []
    page = 1
    per_page = 100

    while page <= max_pages:
        url = f'https://api.github.com/repos/{owner}/{repo}/issues?state=all&per_page={per_page}&page={page}'
        res = requests.get(url, headers=HEADERS)

        if res.status_code != 200:
            print(f"Error fetching issues (status {res.status_code})")
            break

        data = res.json()
        if not data:
            break

        issues.extend(data)

        if len(data) < per_page:
            break

        page += 1

    return issues

def fetch_pull_requests(owner, repo, max_pages=10):
    prs = []
    page = 1
    per_page = 100

    while page <= max_pages:
        url = f'https://api.github.com/repos/{owner}/{repo}/pulls?state=all&per_page={per_page}&page={page}'
        res = requests.get(url, headers=HEADERS)

        if res.status_code != 200:
            print(f"Error fetching pull requests (status {res.status_code})")
            break

        data = res.json()
        if not data:
            break

        prs.extend(data)

        if len(data) < per_page:
            break

        page += 1

    return prs

def fetch_commits(owner, repo, max_pages=10):
    commits = []
    page = 1
    per_page = 100

    while page <= max_pages:
        url = f'https://api.github.com/repos/{owner}/{repo}/commits?per_page={per_page}&page={page}'
        res = requests.get(url, headers=HEADERS)

        if res.status_code != 200:
            print(f"Error fetching commits (status {res.status_code})")
            break

        data = res.json()
        if not data:
            break

        commits.extend(data)

        if len(data) < per_page :
            break  # Last page

        page += 1

    return commits


def clean_repo_data(repo_json):
    return {
        'name': repo_json['name'],
        'owner': repo_json['owner']['login'],
        'stars': repo_json['stargazers_count'],
        'forks': repo_json['forks_count'],
        'open_issues': repo_json['open_issues_count'],
        'watchers': repo_json['watchers_count'],
        'created_at': repo_json['created_at'],
    }

def clean_commits(commits_json):
    return [
        {
            'sha': c['sha'],
            'author': c['commit']['author']['name'],
            'date': c['commit']['author']['date'],
            'message': c['commit']['message']
        }
        for c in commits_json
    ]

def clean_pull_requests(prs_json):
    return [
        {
            'id': pr['id'],
            'title': pr['title'],
            'state': pr['state'],
            'created_at': pr['created_at'],
            'closed_at': pr['closed_at'],
            'merged_at': pr.get('merged_at'),
            'user': pr['user']['login']
        }
        for pr in prs_json
    ]

def clean_issues(issues_json):
    return [
        {
            'id': issue['id'],
            'title': issue['title'],
            'state': issue['state'],
            'created_at': issue['created_at'],
            'closed_at': issue.get('closed_at'),
            'user': issue['user']['login']
        }
        for issue in issues_json if 'pull_request' not in issue
    ]

def clean_contributors(contrib_json):
    return [
        {
            'login': c['login'],
            'contributions': c['contributions']
        }
        for c in contrib_json
    ]

@app.get("/fetch")
def fetch_repo(owner: str = Query(...), repo: str = Query(...)):

    try:
        repo_raw = fetch_repo_data(owner, repo)
        commits_raw = fetch_commits(owner, repo)
        prs_raw = fetch_pull_requests(owner, repo)
        issues_raw = fetch_issues(owner, repo)
        contributors_raw = fetch_contributors(owner, repo)

        data = {
            "repo": clean_repo_data(repo_raw),
            "commits": clean_commits(commits_raw),
            "pull_requests": clean_pull_requests(prs_raw),
            "issues": clean_issues(issues_raw),
            "contributors": clean_contributors(contributors_raw),

        }

        return data
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT)
