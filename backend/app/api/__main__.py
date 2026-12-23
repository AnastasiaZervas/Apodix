"""python -m app.api: serve the API on APODIX_HOST:APODIX_PORT (default 127.0.0.1:8000)."""

import uvicorn

from app.api.main import create_app
from app.api.settings import Settings

if __name__ == "__main__":
    settings = Settings()
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port)
