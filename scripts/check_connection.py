import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.core.exceptions import HttpResponseError

load_dotenv()

endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
deployment_name = os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME")

if not endpoint or not deployment_name:
    raise ValueError("Check your .env file. Required settings are missing.")

try:
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(
            endpoint=endpoint,
            credential=credential
        ) as project
    ):
        print("Connected to Foundry project!")

        print("\nChecking model deployments...")
        deployments = list(project.deployments.list())

        for deployment in deployments:
            print(" -", deployment.name)

        if any(d.name == deployment_name for d in deployments):
            print(f"\nGPT deployment found: {deployment_name}")
        else:
            print(f"\nDeployment not found: {deployment_name}")

except HttpResponseError as e:
    print(f"Azure error: {e.status_code}")
    print(e.message)

except Exception as e:
    print("Connection failed:", e)
