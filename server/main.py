from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    # TODO verify db connectivity
    return {"status": "healthy"}

@app.get("/")
async def root():
    return {"message": "Hello World"}
