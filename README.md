
# CineMatch — Movie Recommendation System

CineMatch is a full-stack movie recommendation platform built with React, FastAPI, and MySQL. It provides movie discovery, personalized recommendations, ratings, reviews, and personal movie collections through an interactive web interface.

## Features

### Movie Discovery
- Browse and explore movies.
- Search movies and filter by genre.
- View detailed movie information.
- Discover popular movies and similar movies.

### Recommendation Engine

CineMatch combines three recommendation approaches:

- **Content-Based Filtering:** Recommends movies based on movie genres and tags.
- **Collaborative Filtering:** Generates recommendations using user rating patterns.
- **Popularity-Based Filtering:** Recommends popular movies using rating statistics.

### User Features
- User registration and authentication.
- JWT-based authentication.
- User profile management.
- Rate and review movies.
- View personal ratings.
- Manage Watch Later, Favorites, and Watched collections.

### Admin Dashboard
- View platform analytics.
- Monitor users, movies, ratings, and collections.
- Explore popular and most-rated movies.
- View recent registrations and ratings.
- Search and manage users.
- Activate or deactivate user accounts.
- View global user collections.

### Docker Support
- Dockerized frontend, backend, and database.
- Docker Compose for managing all services.
- Nginx reverse proxy for frontend and backend communication.
- Persistent MySQL storage.
- Persistent recommendation model artifacts.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| UI & Routing | CSS, Lucide React, React Router |
| API Client | Axios |
| Backend | Python, FastAPI |
| Database | MySQL 8.4 |
| ORM | SQLAlchemy |
| Authentication | JWT, Argon2 |
| Recommendation | Pandas, NumPy, SciPy, Scikit-learn |
| Model Persistence | Joblib |
| Web Server | Nginx |
| Containerization | Docker, Docker Compose |
| Package Management | uv, npm |

---

## Project Architecture

```text
                  User
                   |
                   v
             React Frontend
                + Nginx
                   |
             /api/v1 requests
                   |
                   v
              FastAPI Backend
                   |
          +--------+---------+
          |                  |
          v                  v
      MySQL Database    Recommendation
                           Engine
                              |
                 +------------+------------+
                 |            |            |
                 v            v            v
              Content    Collaborative  Popularity
               Based       Filtering     Based
```

---

## Project Structure

```text
Movie Recommendation/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── nginx/
│   ├── Dockerfile
│   └── package.json
│
├── recommendation/
│   ├── engine.py
│   ├── collaborative.py
│   ├── content_based.py
│   └── popularity.py
│
├── database/
│   └── schema.sql         # Database schema only
│
├── data/                  # Local dataset files (not tracked)
├── artifacts/             # Trained model cache (not tracked)
├── backups/               # Local database backups (not tracked)
│
├── compose.yaml
├── docker.env.example
├── .dockerignore
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## Run with Docker (Recommended)

### Prerequisites

Install:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Git

Make sure Docker Desktop is running.

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd cinematch
```

### 2. Prepare environment configuration

Create your local Docker environment file from the example template:

```bash
cp docker.env.example .env.docker
```

Update `.env.docker` with your own credentials:

```env
DB_HOST=mysql
DB_PORT=3306
DB_NAME=cinematch_db
DB_USER=cinematch_user
DB_PASSWORD=your_database_password

JWT_SECRET_KEY=your_long_random_secret

MYSQL_ROOT_PASSWORD=your_strong_root_password
```

Configure your TMDB API token if you want to use TMDB image integration.

Never commit `.env.docker` or any file containing real credentials. The repository includes only `docker.env.example` with placeholder values.

### 3. Prepare dataset files

The recommendation engine expects these files:

```text
data/
├── processed/
│   ├── movies_processed.pkl
│   ├── ratings_processed.pkl
│   └── tags_content.pkl
│
└── raw/
    └── links.csv
```

These dataset files are not included in the Git repository. Place the required files in their respective locations before starting the application.

### 4. Database initialization

The repository includes a schema-only SQL file:

```text
database/schema.sql
```

Docker Compose mounts this file into the MySQL initialization directory:

```text
/docker-entrypoint-initdb.d/01-schema.sql
```

When MySQL initializes a new, empty data volume, it automatically executes the SQL file and creates the required database tables, indexes, and constraints.

**Important:**

- The SQL file contains database structure only, not user records, ratings, or other personal data.
- MySQL initialization scripts run automatically only when the database data directory is initialized for the first time.
- Existing MySQL volumes are not re-imported or modified by initialization scripts on subsequent starts.
- Existing database data is preserved when containers are stopped without deleting their volumes.

### 5. Start the application

Build and start all services:

```bash
docker compose --env-file .env.docker up -d --build
```

For subsequent starts:

```bash
docker compose --env-file .env.docker up -d
```

### 6. Access the application

| Service | URL |
|---|---|
| CineMatch Frontend | http://localhost:8080 |
| Backend Health | http://localhost:8080/health |
| API Documentation | http://localhost:8080/docs |

### 7. Check container status

```bash
docker compose --env-file .env.docker ps
```

View backend logs:

```bash
docker compose --env-file .env.docker logs backend
```

View all service logs:

```bash
docker compose --env-file .env.docker logs
```

### 8. Stop the application

```bash
docker compose --env-file .env.docker down
```

**Data safety:** Do not use `docker compose down -v` unless you intentionally want to delete the persistent MySQL volume.

---

## Local Development

### Backend

Install Python dependencies:

```bash
pip install -r backend/requirements.txt
```

Configure the backend environment file and ensure the required MySQL database and dataset files are available.

Start the backend from the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend documentation:

```text
http://localhost:8000/docs
```

### Frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` or a Vite development proxy to point API requests to the backend during local development.

---

## API Documentation

CineMatch provides REST APIs through FastAPI.

After starting the backend, interactive API documentation is available at:

```text
http://localhost:8080/docs
```

Main API areas include:

- Authentication
- Movies
- Recommendations
- Ratings and Reviews
- User Collections
- Admin Dashboard

---

## Environment & Data Security

The following files and directories are intentionally excluded from Git:

- Environment files and credentials.
- Database backups.
- Movie datasets.
- Trained recommendation model artifacts.
- Python virtual environments.
- Frontend build output and dependencies.

The repository includes a schema-only database initialization file. Personal database backups and actual user records should remain private.

Keep your local environment files and database backups secure.

---

## Future Improvements

- Improved recommendation evaluation and ranking.
- More advanced hybrid recommendation strategies.
- Recommendation performance optimization.
- Expanded analytics and monitoring.
- Cloud deployment.

---

## License

Add a license to this repository if you intend to distribute or reuse the project under specific terms.

---

**CineMatch — Discover movies you'll love.**
