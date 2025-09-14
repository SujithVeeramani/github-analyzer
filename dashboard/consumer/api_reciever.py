from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os
from pymongo.mongo_client import MongoClient


app = FastAPI()

MONGO_URI = os.getenv("MONGO_URI")
mongo_client = MongoClient(MONGO_URI)
db = mongo_client["github_analytics"]
collection = db["repo_data"]
PRODUCER_API = os.getenv("PRODUCER_API")


@app.post("/fetch")
async def fetch_from_windows(req: RepoRequest):
    owner = req.owner
    repo = req.repo
    try:
        url = f"{PRODUCER_API}/fetch?owner={owner}&repo={repo}"
        res = requests.get(url)

        if res.status_code != 200:
            return {"status": "error", "detail": res.text}

        data = res.json()
        collection.update_one(
            {"repo.name": repo, "repo.owner": owner},
            {"$set": data},
            upsert=True
        )

        return {"status": "success", "message": f"{owner}/{repo} data stored."}

    except Exception as e:
        return {"status": "error", "detail": str(e)}

@app.get(" t")
async def list_repos():
    results = collection.find({}, {"_id": 0, "repo.name": 1, "repo.owner": 1})
    return list(results)
