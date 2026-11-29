from app.core.redis import redis_client

async def test_redis():

    await redis_client.set(
        "test:conversation",
        "Hello Redis"
    )

    result = await redis_client.get(
        "test:conversation"
    )

    print("Result:", result)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_redis())