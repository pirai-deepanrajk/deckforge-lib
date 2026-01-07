from pymongo import MongoClient
from typing import Any, Dict, List, Optional

class MongoDBService:
    def __init__(self, connection_url: str, db_name: str):
        self.client = MongoClient(connection_url)
        self.db = self.client[db_name]

    def insert_one(self, collection_name: str, document: Dict[str, Any]) -> str:
        result = self.db[collection_name].insert_one(document)
        return str(result.inserted_id)

    def find_one(self, collection_name: str, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        return self.db[collection_name].find_one(query)

    def find_many(self, collection_name: str, query: Dict[str, Any], limit: int = 100) -> List[Dict[str, Any]]:
        return list(self.db[collection_name].find(query).limit(limit))

    def update_one(self, collection_name: str, query: Dict[str, Any], update_data: Dict[str, Any]) -> int:
        result = self.db[collection_name].update_one(query, {"$set": update_data})
        return result.modified_count

    def delete_one(self, collection_name: str, query: Dict[str, Any]) -> int:
        result = self.db[collection_name].delete_one(query)
        return result.deleted_count

    def close(self):
        self.client.close()
