# FastAPI CRUD Users

A simple single-page CRUD application using HTML, CSS, JavaScript, FastAPI, and MySQL. The application uses a database named `crud_python` and a `users` table with `firstName`, `lastName`, `emailId`, and `password` columns.

## Requirements

- Python 3.10 or later
- MySQL Server 8.0 or later (MySQL 5.7 may also work)
- `pip`

## 1. Configure MySQL

Start MySQL and create a database user that can connect to the server. The application creates the database and table automatically, but you can also run:

```sql
SOURCE database.sql;
```

From MySQL's command line, run `SOURCE` with the full path if needed.

## 2. Configure the application

Open a terminal in this project directory.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and enter your MySQL credentials:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud_python
```

The database name is fixed in the startup script. If you change `MYSQL_DATABASE`, also update the database name in `main.py` and `database.sql`.

## 3. Run the application

With the virtual environment active:

```bash
python -m uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/`. The page is a single-page interface for create, read, update, and delete operations.

Alternatively, run `python app.py`.

API documentation is available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

All browser requests use relative URLs, so the page, static files, and API remain on the same origin.

## API operations

| Operation | Method | URL |
| --- | --- | --- |
| List users | GET | `/api/users` |
| Create user | POST | `/api/users` |
| Update user | PATCH | `/api/users/{id}` |
| Delete user | DELETE | `/api/users/{id}` |

Create and update JSON example:

```json
{
  "firstName": "Ada",
  "lastName": "Lovelace",
  "emailId": "ada@example.com",
  "password": "secret123"
}
```

The password field is stored in MySQL in the requested `password` column. This demonstration does not implement authentication or password hashing. Do not use it with real credentials in production.

## Troubleshooting

- **Connection refused:** confirm MySQL is running and that `MYSQL_HOST` and `MYSQL_PORT` match your server.
- **Access denied:** verify `MYSQL_USER` and `MYSQL_PASSWORD` in `.env`.
- **Database/table missing:** restart FastAPI. Startup creates `crud_python` and `users` automatically.
- **Email already exists:** email addresses must be unique.
- **Port already in use:** start with `uvicorn main:app --reload --port 8001`, then open `http://127.0.0.1:8001/`.
- **404 on a page:** use `/` and do not add or remove a trailing slash. API URLs are listed above.