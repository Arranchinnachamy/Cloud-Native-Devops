import json
import redis

from app.config import Config

redis_client = redis.Redis.from_url(
    Config.REDIS_URL,
    decode_responses=True
)

def get_cache(key):
    value = redis_client.get(key)

    if value:
        return json.loads(value)

    return None

def set_cache(key, value, expiration=60):
    redis_client.setex(
        key,
        expiration,
        json.dumps(value)
    )

def delete_cache(key):
    redis_client.delete(key)
