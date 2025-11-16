#!/usr/bin/env bash
# quick start: run redis with docker and start the server

docker compose up --build
docker run -d --name mcp-redis -p 6379:6379 redis:latest


uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload