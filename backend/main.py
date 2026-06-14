"""FastAPI application entrypoint."""
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from backend.retriever import HybridRetriever
from backend.generator import AnswerGenerator
from backend.audit import audit_logger
from backend.rbac import rbac
from backend.config import settings
import uvicorn

app = FastAPI(title=settings.app_name)

# Global services (initialized at startup)
retriever = HybridRetriever()
generator = AnswerGenerator()

class LoginRequest(BaseModel):
    username: str

class QueryRequest(BaseModel):
    username: str
    query: str

def verify_user(username: str):
    if username not in rbac.users:
        raise HTTPException(status_code=401, detail="Invalid user")
    return username

@app.post("/login")
async def login(req: LoginRequest):
    user = rbac.users.get(req.username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {"status": "ok", "user": req.username, "department": user["department"]}

@app.post("/query")
async def query_endpoint(req: QueryRequest, _: str = Depends(verify_user)):
    retrieved = retriever.retrieve(req.query, req.username)
    response = generator.generate(req.query, retrieved, req.username)
    audit_logger.log(req.username, req.query,
                     [c["source"] for c in response.get("citations", [])],
                     response.get("confidence_score", 0))
    return {
        "query": req.query,
        "answer": response["answer"],
        "confidence": response["confidence_score"],
        "citations": response["citations"],
        "context_used": response["context_used"]
    }

@app.post("/ingest")
async def ingest_endpoint(username: str = Depends(verify_user)):
    if username != "admin":
        raise HTTPException(status_code=403, detail="Only admin can trigger ingestion")
    from backend.ingest import main as ingest_main
    ingest_main()
    global retriever
    retriever = HybridRetriever()  # reload BM25 and Chroma
    return {"status": "ingestion complete"}

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)