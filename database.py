from pymongo import MongoClient
import config

client = MongoClient(config.MONGO_URL)
db = client["yasy_bot"]
settings = db["settings"]

def get_data():
    data = settings.find_one({"_id": 1})
    if not data:
        data = {
            "_id": 1,
            "welcome": config.DEFAULT_WELCOME,
            "image": config.DEFAULT_IMAGE,
            "mode": config.DEFAULT_MODE
        }
        settings.insert_one(data)
    return data

def update_data(key, value):
    settings.update_one(
        {"_id": 1},
        {"$set": {key: value}},
        upsert=True
    )
