from dotenv import load_dotenv
from azure.cosmos.aio import CosmosClient, ContainerProxy, DatabaseProxy
from azure.cosmos import PartitionKey
import os
from dataclasses import dataclass, field

load_dotenv()
# Connection credentials
AZURE_COSMOS_ENDPOINT = os.getenv("AZURE_COSMOS_ENDPOINT", None)
AZURE_COSMOS_KEY = os.getenv("AZURE_COSMOS_KEY", None)

# Databases name to be used globally
USER_DB = "users_db"
RESUME_DB = "resumes_db"
USER_CONTAINER = "users"
USER_CONTAINER_PKEY = "/email"
RESUME_CONTAINER = "resumes"
RESUME_CONTAINER_PKEY = "/user_id"

if AZURE_COSMOS_ENDPOINT is None or AZURE_COSMOS_KEY is None:
    raise KeyError("Environment variable not found.")


# Centralized database, managed connection to both db, container, and blob(TBC)
@dataclass
class DatabaseManager:
    # Main connection to cosmos and default resources
    cosmos_client: CosmosClient = CosmosClient(
        url=AZURE_COSMOS_ENDPOINT, credential=AZURE_COSMOS_KEY
    )
    databases: dict[str, DatabaseProxy] = field(
        default_factory=dict[str, DatabaseProxy]
    )
    containers: dict[str, ContainerProxy] = field(
        default_factory=dict[str, ContainerProxy]
    )

    # Initialize aio database asynchronously in lifespan
    async def init_db(self):
        # Database initialization
        self.databases[USER_DB] = (
            await self.cosmos_client.create_database_if_not_exists(id=USER_DB)
        )
        self.databases[RESUME_DB] = (
            await self.cosmos_client.create_database_if_not_exists(id=RESUME_DB)
        )

        # Container initialization
        self.containers[f"{USER_DB}_{USER_CONTAINER}"] = await self.databases[
            USER_DB
        ].create_container_if_not_exists(
            id=USER_CONTAINER, partition_key=PartitionKey(USER_CONTAINER_PKEY)
        )

        self.containers[f"{RESUME_DB}_{RESUME_CONTAINER}"] = await self.databases[
            RESUME_DB
        ].create_container_if_not_exists(
            id=RESUME_CONTAINER, partition_key=PartitionKey(RESUME_CONTAINER_PKEY)
        )

    # Function to access db's container
    async def get_container(self, db_name: str, container_name: str) -> ContainerProxy:
        container_key = f"{db_name}_{container_name}"

        if container_key not in self.containers.keys():
            if db_name not in self.databases.keys():
                raise KeyError("Invalid database name")
            raise KeyError("Invalid container name")

        return self.containers[container_key]

    # Close connection
    async def close(self):
        await self.cosmos_client.close()


# Global instance of dbmanager
db_manager = DatabaseManager()
