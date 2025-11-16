from fastapi import FastAPI
from app.api.v1 import endpoints
from app.cache.redis_cache import init_redis, close_redis


app = FastAPI(title="MCP Server (Redis cache)")
app.include_router(endpoints.router, prefix="/api/v1")


@app.on_event('startup')
async def on_startup():
	await init_redis()


@app.on_event('shutdown')
async def on_shutdown():
	await close_redis()


@app.get('/')
async def root():
	return {"status": "ok"}