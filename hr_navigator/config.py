
import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    endpoint: str
    model: str
    vector_store_id: str
    employee_id: str = "E101"


def load_settings():
    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    model = os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME")
    vector_store_id = os.getenv("VECTOR_STORE_ID")

    missing = []

    if not endpoint:
        missing.append("FOUNDRY_PROJECT_ENDPOINT")
    if not model:
        missing.append("FOUNDRY_MODEL_DEPLOYMENT_NAME")
    if not vector_store_id:
        missing.append("VECTOR_STORE_ID")

    if missing:
        raise SystemExit(
            "Missing environment variables: " + ", ".join(missing)
        )

    return Settings(
        endpoint=endpoint,
        model=model,
        vector_store_id=vector_store_id
    )
