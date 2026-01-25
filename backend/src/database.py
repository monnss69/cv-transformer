from dotenv import load_dotenv
from azure.cosmos.aio import CosmosClient, ContainerProxy, DatabaseProxy
from azure.identity import DefaultAzureCredential
import os
from dataclasses import dataclass

load_dotenv()
AZURE_COSMOS_ENDPOINT = os.getenv("AZURE_COSMOS_ENDPOINT", "")
credential = DefaultAzureCredential()


@dataclass
class DatabaseManager:
    cosmos_client: CosmosClient = CosmosClient.from_connection_string(
        conn_str=AZURE_COSMOS_ENDPOINT
    )
    container: dict[str, ContainerProxy] = dict()

    async def init_db(self):
        user_db = await self.cosmos_client.create_database_if_not_exists(id="user_db")
        resume_db = await self.cosmos_client.create_database_if_not_exists(
            id="resume_db"
        )

db_manager = DatabaseManager()