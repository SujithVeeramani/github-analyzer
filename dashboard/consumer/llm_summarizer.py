import os
import json
import google.generativeai as genai


genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-pro")

def generate_repo_summary(data: dict) -> str:
    prompt = f"""
    Summarize the health, activity, and maintenance status of the following GitHub repository:

    - Name: {data['repo']['name']}
    - Owner: {data['repo']['owner']}
    - Stars: {data['repo']['stars']}
    - Forks: {data['repo']['forks']}
    - Open Issues: {data['repo']['open_issues']}
    - Commit Count: {len(data.get('commits', []))}
    - Pull Requests: {len(data.get('pull_requests', []))}
    - Contributors: {len(data.get('contributors', []))}

    Respond in 3–4 lines, like a GitHub project review.
    """
    try:
        res = model.generate_content(prompt)
        return res.text.strip()
    except Exception as e:
        return f"⚠️ Gemini Error: {str(e)}"

def ask_question_about_repo(data: dict, question: str) -> str:
    context = {
        "repo": data.get("repo", {}),
        "stats": {
            "commits": len(data.get("commits", [])),
            "pull_requests": len(data.get("pull_requests", [])),
            "issues": len(data.get("issues", [])),
            "contributors": len(data.get("contributors", [])),
        },
        "top_contributors": sorted(
            data.get("contributors", []), key=lambda x: x.get("contributions", 0), reverse=True
        )[:5]
    }

    full_prompt = f"""
    You are an expert GitHub project analyst.
    Here’s a snapshot of a repository:

    {json.dumps(context, indent=2)}

    Now answer this question: {question}
    """

    try:
        res = model.generate_content(full_prompt)
        return res.text.strip()
    except Exception as e:
        return f"⚠️ Gemini Error: {str(e)}"

def generate_repo_tags(data: dict) -> list:
    prompt = f"""
    Analyze this GitHub repo and return 3–5 tags describing its nature.

    Examples: #well-maintained, #highly-active, #needs-maintenance, #community-driven

    Repo data:
    Name: {data['repo']['name']}
    Owner: {data['repo']['owner']}
    Stars: {data['repo']['stars']}
    Open Issues: {data['repo']['open_issues']}
    Commits: {len(data['commits'])}
    PRs: {len(data['pull_requests'])}
    Contributors: {len(data['contributors'])}

    Only return a comma-separated list of tags.
    """

    try:
        res = model.generate_content(prompt)
        return [t.strip() for t in res.text.split(",")]
    except Exception as e:
        return "[f\"#gemini_error: {str(e)}\"]"
