docker compose -f docker-compose2.yml up -d
python -m uvicorn main:app --host 0.0.0.0 --port 8000
docker compose -f docker-compose.yml up -d --build
docker compose -f docker-compose.yml down