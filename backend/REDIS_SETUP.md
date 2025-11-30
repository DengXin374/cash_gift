# Redis Configuration Guide

## Overview

This application uses Redis for caching and session management. The Redis instance is deployed at `1.15.215.105:6379` with password authentication.

## Configuration Steps

### 1. Set Redis Password

Edit the `backend/.env` file and replace `your-redis-password` with the actual Redis password:

```bash
REDIS_URL=redis://:YOUR_ACTUAL_PASSWORD@1.15.215.105:6379/0
```

**Redis URL Format:**
```
redis://:password@host:port/database
```

- `:password` - The colon before password is required for authentication
- `host` - Redis server address (1.15.215.105)
- `port` - Redis port (6379)
- `database` - Redis database number (0 is default)

### 2. Test Redis Connection

Run the test script to verify the connection:

```bash
cd backend
python test_redis_connection.py
```

**Expected output:**
```
Attempting to connect to Redis...
✓ Redis PING successful: True
✓ Redis SET/GET successful: test_value
✓ Redis DELETE successful

✓ All Redis operations successful!
Redis is properly configured and connected.
```

### 3. Common Issues

#### Connection Refused
- Check if Redis server is running
- Verify firewall allows connections to port 6379
- Ensure the IP address is correct

#### Authentication Failed
- Verify the password is correct
- Check for extra spaces in the password
- Ensure the password format in URL is correct (`:password@`)

#### Timeout
- Check network connectivity to 1.15.215.105
- Verify Redis is listening on the correct interface (not just localhost)

## Usage in Application

### Get Redis Client

```python
from app.core.redis import get_redis

async def some_function():
    redis_client = await get_redis()
    
    # Set a value with expiration
    await redis_client.set("key", "value", ex=3600)
    
    # Get a value
    value = await redis_client.get("key")
    
    # Delete a key
    await redis_client.delete("key")
```

### Using as FastAPI Dependency

```python
from fastapi import Depends
from redis.asyncio import Redis
from app.core.redis import get_redis

@router.get("/cached-data")
async def get_cached_data(redis: Redis = Depends(get_redis)):
    cached = await redis.get("data_key")
    if cached:
        return {"data": cached, "source": "cache"}
    
    # Fetch from database and cache
    data = fetch_from_db()
    await redis.set("data_key", data, ex=300)
    return {"data": data, "source": "database"}
```

## Redis Operations

### Common Commands

```python
# String operations
await redis.set("key", "value", ex=60)  # Set with 60s expiration
await redis.get("key")
await redis.delete("key")

# Hash operations
await redis.hset("user:1", "name", "John")
await redis.hget("user:1", "name")
await redis.hgetall("user:1")

# List operations
await redis.lpush("queue", "item1")
await redis.rpop("queue")

# Set operations
await redis.sadd("tags", "python", "redis")
await redis.smembers("tags")

# Expiration
await redis.expire("key", 3600)  # Set expiration
await redis.ttl("key")  # Get time to live
```

## Security Notes

1. **Never commit `.env` file** - It contains sensitive passwords
2. **Use strong passwords** - Redis password should be complex
3. **Restrict network access** - Only allow trusted IPs to connect
4. **Use SSL/TLS** - For production, consider using `rediss://` (Redis with SSL)

## Production Considerations

### Connection Pooling

The Redis client is configured with connection pooling (max 10 connections). Adjust in `app/core/redis.py`:

```python
cls._client = await redis.from_url(
    settings.REDIS_URL,
    max_connections=10,  # Adjust based on load
)
```

### High Availability

For production, consider:
- Redis Sentinel for automatic failover
- Redis Cluster for horizontal scaling
- Regular backups with RDB/AOF persistence

### Monitoring

Monitor these metrics:
- Connection count
- Memory usage
- Hit/miss ratio
- Command latency

## Troubleshooting

### Check Redis Server Status

```bash
# From Redis server
redis-cli -h 1.15.215.105 -a YOUR_PASSWORD ping
```

### View Redis Logs

Check Redis server logs for connection attempts and errors.

### Test with redis-cli

```bash
redis-cli -h 1.15.215.105 -p 6379 -a YOUR_PASSWORD
> PING
PONG
> SET test "hello"
OK
> GET test
"hello"
```

## Contact

If you encounter issues with Redis configuration, please check:
1. The `.env` file has the correct password
2. Network connectivity to 1.15.215.105:6379
3. Redis server is running and accepting connections
