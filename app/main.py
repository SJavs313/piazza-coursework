from fastapi import FastAPI

app = FastAPI(
    title="Piazza API",
    description="Discussion platform for Advanced Cloud Computing coursework",
    version="0.1.0"
)


@app.get("/health")
def health_check():
    return {"status": "ok"}
    