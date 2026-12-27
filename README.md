# Three-Tier Task Manager

A containerized three-tier web application for managing tasks. It uses a React frontend, a Flask REST API, and a MySQL database, all orchestrated with Docker Compose.

## Architecture

```
Browser ──> Frontend (React + nginx) ──> Backend (Flask + gunicorn) ──> Database (MySQL 8.4)
             port 8080 (host)              internal only                internal only
```

- **Frontend:** React (Vite) built into static files and served by nginx. nginx also proxies `/api` requests to the backend, so the browser talks to a single origin.
- **Backend:** Flask REST API served by gunicorn. It creates a connection pool and retries the database connection on startup.
- **Database:** MySQL 8.4 with a named volume for persistent data. It's reachable only from the backend.

## Tech Stack

- React 18, Vite
- Python 3.12, Flask, gunicorn, mysql-connector-python
- MySQL 8.4
- nginx 1.27
- Docker and Docker Compose

## Project Structure

```
.
├── docker-compose.yml     # Defines db, backend, and frontend services
├── .env.example           # Environment variable template
├── db/
│   └── init.sql           # Creates the tasks table on first start
├── backend/
│   ├── app.py             # Flask API
│   ├── requirements.txt
│   └── Dockerfile
└── frontend/
    ├── src/               # React components and API client
    ├── nginx.conf         # Static file serving and /api proxy
    ├── package.json
    └── Dockerfile
```

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) with Docker Compose v2

## Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/three-tier-task-manager.git
   cd three-tier-task-manager
   ```

2. Create your environment file and set real passwords:
   ```bash
   cp .env.example .env
   ```

3. Build and start all services:
   ```bash
   docker compose up -d --build
   ```

4. Open the app at **http://localhost:8080**

## Configuration

Set these values in `.env`:

| Variable             | Description                                   | Default        |
|----------------------|-----------------------------------------------|----------------|
| `MYSQL_ROOT_PASSWORD`| MySQL root password                           | (required)     |
| `DB_USER`            | Application database user                     | `taskuser`     |
| `DB_PASSWORD`        | Application database password                 | (required)     |
| `FRONTEND_PORT`      | Host port for the web app                     | `8080`         |

`.env` is git-ignored. Never commit real passwords.

## API Reference

| Method | Endpoint             | Description                  |
|--------|----------------------|------------------------------|
| GET    | `/api/health`        | Health check (includes DB)   |
| GET    | `/api/tasks`         | List all tasks               |
| GET    | `/api/tasks/<id>`    | Get one task                 |
| POST   | `/api/tasks`         | Create a task (`title` required) |
| PUT    | `/api/tasks/<id>`    | Update a task                |
| DELETE | `/api/tasks/<id>`    | Delete a task                |

Example:
```bash
curl -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write README"}'
```

## Useful Commands

```bash
docker compose ps                  # Check service status
docker compose logs -f backend     # Follow backend logs
docker compose down                # Stop containers (keeps data)
docker compose down -v             # Stop containers and delete database data
```

## Verifying the Deployment

```bash
curl http://localhost:8080/api/health
# {"database":"up","status":"ok"}
```

## Troubleshooting

- **Backend restarts or health check returns 503:** Check `docker compose logs db` and confirm `DB_PASSWORD` in `.env` matches the password the database was created with.
- **Access denied when connecting to MySQL:** The database volume keeps the password from its first creation. Run `docker compose down -v` to reset it (this deletes data).
- **Port 8080 already in use:** Set `FRONTEND_PORT` in `.env` to another port.

## Roadmap

- User authentication
- Task due dates and priorities
- Automated tests and CI pipeline
- Deployment to AWS (ECS and RDS)

## License

MIT
