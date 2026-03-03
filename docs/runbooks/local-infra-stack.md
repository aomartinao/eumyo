# Local Infrastructure Stack (EUMYO-102)

## Services

`docker-compose.yml` provisions:
- PostgreSQL 16 on `localhost:5432`
- Redis 7 on `localhost:6379`
- MinIO API on `localhost:9000`
- MinIO Console on `localhost:9001`

The `minio-init` service auto-creates bucket: `eumyo-raw-snapshots`.

## Start

```bash
make infra-up
```

## Health checks

- Postgres:
```bash
docker exec -it eumyo-postgres pg_isready -U postgres
```
- Redis:
```bash
docker exec -it eumyo-redis redis-cli ping
```
- MinIO:
Open `http://localhost:9001` (user/password: `minioadmin`/`minioadmin`).

## Stop

```bash
make infra-down
```

## Reset volumes

```bash
docker compose down -v
```
