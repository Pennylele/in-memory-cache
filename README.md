# 🚀 Distributed, TTL-Backed LRU Cache Server

A high-performance, thread-safe, in-memory cache application built with **Python 3.14** and **FastAPI**. This system implements a strict **Least Recently Used (LRU)** eviction policy combined with an asynchronous **Time-To-Live (TTL)** janitor for automated memory management.

## ✨ Features

-   **$O(1)$ Performance:** Constant-time lookups and updates using a Hash Map + Doubly Linked List hybrid structure.
-   **Thread-Safe:** Protected by mutual exclusion locks to ensure data integrity in high-concurrency environments.
-   **LRU Eviction:** Automatically drops the oldest items when reaching maximum capacity.
-   **TTL Support:** Optional expiration for every key, with both "lazy" (on-access) and "active" (background janitor) eviction.
-   **API Ready:** Fully documented RESTful API via FastAPI and OpenAPI (Swagger).
-   **Containerized:** Ready for deployment with Docker and Docker Compose.

## 🛠️ Tech Stack

-   **Language:** [Python 3.14](https://www.python.org/)
-   **Framework:** [FastAPI](https://fastapi.tiangolo.com/)
-   **Package Manager:** [uv](https://github.com/astral-sh/uv)
-   **Infrastructure:** Docker & Docker Compose

## 🚀 Getting Started

### Prerequisites

-   Python 3.12+ (3.14 recommended)
-   [uv](https://github.com/astral-sh/uv) (optional but recommended for speed)
-   Docker (optional for containerized run)

### Local Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd in-memory-cache
    ```

2.  **Install dependencies:**
    Using `uv`:
    ```bash
    uv sync
    ```
    Or using `pip`:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the server:**
    ```bash
    uv run fastapi run main.py
    ```
    The API will be available at `http://localhost:8000`.

### Running with Docker

```bash
docker-compose up --build
```

## 📖 API Documentation

Once the server is running, visit the interactive docs:
-   **Swagger UI:** `http://localhost:8000/docs`
-   **ReDoc:** `http://localhost:8000/redoc`

### Core Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/cache` | Set a key-value pair with optional `ttl_seconds`. |
| `GET` | `/api/cache/{key}` | Retrieve a value and update its LRU position. |
| `DELETE` | `/api/cache/{key}` | Manually invalidate and remove an item. |

## 🧪 Project Structure

-   `structures.py`: Low-level Doubly Linked List and Node mechanics.
-   `engine.py`: The thread-safe Cache Engine and background Janitor thread.
-   `main.py`: FastAPI routes and application entry point.
-   `models.py`: Pydantic models for request/response validation.
-   `problem.md`: Detailed problem statement and requirements.
-   `plan.md`: Technical implementation strategy.

## 📝 License

This project is open-source and available under the MIT License.
