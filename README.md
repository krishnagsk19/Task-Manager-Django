# Task Manager Full-Stack & REST API

A production-ready Django & Django REST Framework (DRF) Task Management application featuring JWT authentication, strict per-user data isolation, filtering/search/ordering, standardized JSON error envelopes, interactive OpenAPI 3.0 documentation, and an automated `APITestCase` suite.

## Tech Stack
- **Backend:** Python 3.14, Django 5.2, Django REST Framework
- **Authentication:** `djangorestframework-simplejwt` (Access & Refresh JWTs)
- **Filtering & Docs:** `django-filter`, `drf-spectacular` (Swagger UI & ReDoc)
- **Database:** MySQL 8.0 / SQLite (Test Runner)
- **Deployment:** PythonAnywhere

---

## API Documentation
Once the server is running, interactive documentation is available at:
- **Swagger UI:** `/api/docs/`
- **ReDoc:** `/api/redoc/`
- **OpenAPI Schema:** `/api/schema/`

---

## API Endpoints

### Authentication (`/api/auth/`)
| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/auth/register/` | No | Register a new user account (`username`, `email`, `password`). |
| `POST` | `/api/auth/login/` | No | Obtain JWT `access` and `refresh` tokens. |
| `POST` | `/api/auth/refresh/` | No | Exchange a valid `refresh` token for a new `access` token. |
| `GET` | `/api/auth/me/` | Yes (`Bearer`) | Retrieve the currently authenticated user's profile. |

### Tasks (`/api/tasks/`)
All task endpoints are strictly isolated to the authenticated user (`request.user`).

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/tasks/` | Yes (`Bearer`) | List paginated tasks (`PAGE_SIZE=10`) owned by the user. |
| `POST` | `/api/tasks/` | Yes (`Bearer`) | Create a new task with custom serializer validation. |
| `GET` | `/api/tasks/{id}/` | Yes (`Bearer`) | Retrieve details of a specific task owned by the user. |
| `PUT` | `/api/tasks/{id}/` | Yes (`Bearer`) | Fully update a task owned by the user. |
| `PATCH` | `/api/tasks/{id}/` | Yes (`Bearer`) | Partially update fields (e.g., `status`, `priority`) of a task. |
| `DELETE` | `/api/tasks/{id}/` | Yes (`Bearer`) | Delete a task owned by the user. |

#### Supported Query Parameters on `GET /api/tasks/`
| Parameter | Example | Description |
| :--- | :--- | :--- |
| `status` | `?status=todo` | Filter by status (`todo`, `in_progress`, `done`). |
| `priority` | `?priority=high` | Filter by priority (`low`, `medium`, `high`). |
| `category` | `?category=1` | Filter by category ID. |
| `search` | `?search=JWT` | Case-insensitive search across `title` and `description`. |
| `ordering` | `?ordering=-created_at` | Sort results by `created_at`, `due_date`, `priority`, or `title` (prefix `-` for descending). |
| `page` | `?page=2` | Navigate paginated result pages. |

### Categories (`/api/categories/`)
| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/categories/` | Yes (`Bearer`) | List all available task categories. |
| `POST` | `/api/categories/` | Yes (`Bearer`) | Create a new category (enforces case-insensitive unique names). |
| `GET` | `/api/categories/{id}/` | Yes (`Bearer`) | Retrieve a single category by ID. |
| `PUT` / `PATCH` | `/api/categories/{id}/` | Yes (`Bearer`) | Update an existing category. |
| `DELETE` | `/api/categories/{id}/` | Yes (`Bearer`) | Delete a category. |

---

## Standardized Error Response Format
All `400`, `401`, `403`, `404`, and `405` responses follow a consistent JSON structure:

```json
{
  "success": false,
  "status_code": 400,
  "error": "Validation Error",
  "message": "Please fix the errors below and try again.",
  "errors": {
    "due_date": [
      "High-priority tasks must include a due_date."
    ]
  }
}
