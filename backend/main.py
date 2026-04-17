from fastapi import FastAPI

app = FastAPI(title="TalkTalk")

@app.get("/health")
async def health():
    return {"status": "ok"}
