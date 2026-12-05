import json

from app.config import Settings
from app.main import create_app

if __name__ == "__main__":
    print(json.dumps(create_app(Settings.model_construct(app_env="test")).openapi(), indent=2))
