# FastAPI + MySQL Users CRUD

A full-stack CRUD application for managing users. The browser UI is written in HTML, CSS, and JavaScript; FastAPI exposes the REST API; and MySQL stores the data.

## Features

- Create, read, update, and delete users
- FastAPI request validation with Pydantic
- Automatic MySQL database/table initialization
- Interactive API documentation
- Responsive single-page browser interface
- Unique email constraint
- Relative frontend/API URLs for same-origin requests

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, JavaScript (Fetch API) |
| Backend | Python, FastAPI, Uvicorn |
| Validation | Pydantic and EmailStr |
| Database | MySQL |
| Configuration | python-dotenv |

## Project structure

```text
CRUD-tasks-using-html-js-python-mysql-without-AI/
|-- main.py             # FastAPI app, routes, models, and database startup
|-- config.py           # Reads MySQL settings from environment variables
|-- database.sql        # Optional manual database/table setup
|-- requirements.txt    # Python dependencies
|-- .env.example        # Example environment configuration
|-- static/
|   |-- index.html      # User interface
|   |-- app.js          # Fetch calls and CRUD interactions
|   `-- style.css       # UI styles
`-- INTERVIEW_QA.md      # Project and Python full-stack interview guide
```

## Prerequisites

- Python 3.10 or newer
- MySQL Server 8.0 or newer (MySQL 5.7 may also work)
- `pip`
- Git, if cloning from GitHub

Verify:

```bash
python --version
mysql --version
```

On Windows, use `py --version` if `python --version` is unavailable.

## Installation

### 1. Download the project

```bash
git clone https://github.com/rakshitamnaik/CRUD-tasks-using-html-js-python-mysql-without-AI.git
cd CRUD-tasks-using-html-js-python-mysql-without-AI
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure MySQL

Start MySQL and ensure a database user can connect. The application normally creates `crud_python` and `users` at startup.

To create them manually:

```sql
SOURCE database.sql;
```

On Windows, use the full path if needed:

```sql
SOURCE C:/path/to/CRUD-tasks-using-html-js-python-mysql-without-AI/database.sql;
```

The schema includes:

```sql
id INT NOT NULL AUTO_INCREMENT,
firstName VARCHAR(100) NOT NULL,
lastName VARCHAR(100) NOT NULL,
emailId VARCHAR(255) NOT NULL,
password VARCHAR(255) NOT NULL,
PRIMARY KEY (id),
UNIQUE KEY uq_users_email (emailId)
```

Use `database.sql` for the executable setup script.

### 5. Configure environment variables

**Windows**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux**

```bash
cp .env.example .env
```

Edit `.env`:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud_python
```

Do not commit `.env`. It is ignored by Git.

## Run the application

With the virtual environment active:

```bash
python -m uvicorn main:app --reload
```

Open:

- Application: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

To use another port:

```bash
python -m uvicorn main:app --reload --port 8001
```

Open http://127.0.0.1:8001/.

## Using the application

1. Open http://127.0.0.1:8000/.
2. Enter a first name, last name, email, and password.
3. Select **Create User**.
4. Confirm the new user appears in the table.
5. Select **Edit**, modify fields, and select **Update User**.
6. Select **Delete** and confirm the browser prompt.

The edit form does not require a new password. Leaving it blank preserves the existing password at the API level.

## API reference

| Operation | Method | Endpoint | Success |
| --- | --- | --- | --- |
| List users | GET | `/api/users` | `200 OK` |
| Create user | POST | `/api/users` | `201 Created` |
| Update user | PATCH | `/api/users/{id}` | `200 OK` |
| Delete user | DELETE | `/api/users/{id}` | `204 No Content` |

User responses omit the stored password.

### Create user example

```http
POST /api/users
Content-Type: application/json

{
  "firstName": "Ada",
  "lastName": "Lovelace",
  "emailId": "ada@example.com",
  "password": "secret123"
}
```

Example response:

```json
{
  "id": 1,
  "firstName": "Ada",
  "lastName": "Lovelace",
  "emailId": "ada@example.com"
}
```

### Update user example

```http
PATCH /api/users/1
Content-Type: application/json

{
  "firstName": "Augusta Ada"
}
```

Omitted fields remain unchanged.

### Delete user example

```http
DELETE /api/users/1
```

Successful delete returns no response body.

### Curl examples

Create:

```bash
curl -X POST "http://127.0.0.1:8000/api/users" \
  -H "Content-Type: application/json" \
  -d "{\"firstName\":\"Ada\",\"lastName\":\"Lovelace\",\"emailId\":\"ada@example.com\",\"password\":\"secret123\"}"
```

List:

```bash
curl "http://127.0.0.1:8000/api/users"
```

Update:

```bash
curl -X PATCH "http://127.0.0.1:8000/api/users/1" \
  -H "Content-Type: application/json" \
  -d "{\"lastName\":\"Byron\"}"
```

Delete:

```bash
curl -X DELETE "http://127.0.0.1:8000/api/users/1"
```

## Implementation walkthrough

### Backend

Pydantic validates incoming JSON:

```python
class UserCreate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: EmailStr
    password: str = Field(min_length=6, max_length=255)
```

Database placeholders keep values separate from SQL:

```python
cursor.execute(
    "INSERT INTO users (firstName, lastName, emailId, password) "
    "VALUES (%s, %s, %s, %s)",
    (user.firstName, user.lastName, str(user.emailId), user.password),
)
```

The lifespan handler initializes MySQL before accepting requests:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield
```

### Frontend

`static/app.js` uses `fetch` to call the same-origin API:

```javascript
const response = await fetch("/api/users");
const users = await response.json();
```

The frontend uses DOM APIs to render records and event listeners to perform create, edit, and delete actions.

### Database

The `users` table uses an auto-incrementing primary key and a unique email key. The application commits transactions after inserts, updates, and deletes.

## Security and production notes

This educational project is not a production authentication system.

- Passwords are currently stored in plain text.
- No authentication or authorization is implemented.
- Public API access is not restricted.
- CORS and production secrets require deployment-specific configuration.
- Add password hashing such as Argon2 or bcrypt before storing credentials.
- Use environment-specific database credentials and a production deployment setup.
- Do not expose MySQL to untrusted networks.

## Troubleshooting

| Problem | Check |
| --- | --- |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt`. |
| `Access denied for user` | Check `MYSQL_USER` and `MYSQL_PASSWORD` in `.env`. |
| `Can't connect to MySQL server` | Confirm MySQL is running and `MYSQL_HOST`/`MYSQL_PORT` are correct. |
| Database/table is missing | Restart FastAPI; startup initialization should create them. |
| Email already exists | Use a different email or update the existing user. |
| Port already in use | Start Uvicorn on another port. |
| Browser shows stale changes | Refresh the page or select **Refresh**. |
| PowerShell activation is blocked | Use the process-scoped execution policy command above. |

## Interview preparation

See [INTERVIEW_QA.md](./INTERVIEW_QA.md) for project-specific and common Python full-stack interview questions with answers and code examples.
