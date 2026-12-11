import os
import sys
from dotenv import load_dotenv
import openai as openai_lib
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
vector_store_id = os.getenv("VECTOR_STORE_ID")

if not endpoint or not vector_store_id:
    sys.exit("Error: Check FOUNDRY_PROJECT_ENDPOINT and VECTOR_STORE_ID in .env")

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=endpoint, credential=credential) as project,
    project.get_openai_client() as openai_client,
):
    try:
        store = openai_client.vector_stores.retrieve(vector_store_id)
    except openai_lib.NotFoundError:
        sys.exit("Vector store not found. Check VECTOR_STORE_ID and project access.")

    print("Vector store found:", store.name or store.id)
    print("Status:", store.status)

    files = list(openai_client.vector_stores.files.list(vector_store_id=vector_store_id))
    print("Files in store:", len(files))

    for f in files:
        try:
            name = openai_client.files.retrieve(f.id).filename
        except Exception:
            name = f.id
        print(" -", name, "|", f.status)