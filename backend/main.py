import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("FASTAPI_PORT", "8000"))
    host = os.getenv("FASTAPI_HOST", "0.0.0.0")
    uvicorn.run("backend.api:app", host=host, port=port)
