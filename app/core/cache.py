import redis

redis_client = redis.Redis(
    host='127.0.0.1',        # Stick to 127.0.0.1 for Windows stability
    port=6380,               # <--- UPDATE THIS TO 6380
    db=0,
    decode_responses=True
)

def get_redis_client():
    return redis_client