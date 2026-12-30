# Full-Stack Project Interview Questions and Answers

This guide covers questions for this FastAPI, JavaScript, HTML/CSS, and MySQL CRUD project, followed by commonly asked Python full-stack questions.

## Project-specific questions

### 1. Explain this project in one minute.

This is a full-stack user management application. HTML, CSS, and JavaScript provide the browser interface. JavaScript uses the Fetch API to call FastAPI REST endpoints. FastAPI validates JSON with Pydantic and runs MySQL queries. MySQL stores users in a table with an auto-incrementing ID and a unique email. The browser can create, list, edit, and delete users.

### 2. Why did you use FastAPI?

FastAPI provides request validation, serialization, async support, type hints, and automatic OpenAPI documentation. It is suitable for a small REST API and integrates well with Pydantic.

### 3. What does Pydantic validate in this project?

`UserCreate` requires non-empty first and last names, validates an email, and requires a password of at least six characters:

```python
class UserCreate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: EmailStr
    password: str = Field(min_length=6, max_length=255)
```

Invalid requests produce `422 Unprocessable Entity`.

### 4. How does create-user flow work?

1. The browser validates the form and sends JSON with `fetch`.
2. FastAPI validates the body with `UserCreate`.
3. `create_user` executes a parameterized `INSERT`.
4. MySQL generates the ID.
5. The API reads and returns public user fields.
6. JavaScript reloads the table.

### 5. How does update differ from replacement?

The API uses `PATCH`, so clients may send only changed fields. `UserUpdate` fields are optional. `model_dump(exclude_unset=True)` identifies fields explicitly supplied by the client, and the API builds an update for only those fields.

### 6. How does delete work?

JavaScript asks for confirmation and sends `DELETE /api/users/{id}`. The backend executes `DELETE WHERE id = %s`, checks `rowcount`, and returns `404` when no record exists or `204` after success.

### 7. How is SQL injection prevented?

Values are passed separately from SQL text using MySQL connector placeholders:

```python
cursor.execute(
    "SELECT * FROM users WHERE emailId = %s",
    (email,),
)
```

Never concatenate untrusted values into SQL.

### 8. Why is `emailId` unique?

The schema defines `UNIQUE KEY uq_users_email (emailId)`. Duplicate inserts raise `IntegrityError`; the API converts this to `409 Conflict`.

### 9. How does automatic database initialization work?

The FastAPI lifespan handler calls `initialize_database()` before accepting requests. It connects without selecting a database, creates `crud_python`, selects it, and creates `users` if necessary.

### 10. Why does the application use relative URLs?

URLs such as `/api/users` and `/static/app.js` resolve relative to the current origin. This avoids hardcoding `localhost:8000` in the frontend and keeps UI and API together.

### 11. How does the frontend handle API errors?

`apiRequest` checks `response.ok`. When a request fails, it parses FastAPI's JSON `detail` field and throws an `Error`. The UI catches it and displays the message.

### 12. How are static files served?

FastAPI mounts `static/` at `/static` with `StaticFiles`. The root route returns `static/index.html`, and the HTML loads `/static/style.css` and `/static/app.js`.

### 13. What is the difference between GET and PATCH?

- GET retrieves a resource and does not modify server state.
- PATCH partially modifies an existing resource.
- POST creates a resource.
- DELETE removes a resource.

### 14. What status codes does this project use?

- `200 OK`: successful GET/PATCH
- `201 Created`: user created
- `204 No Content`: user deleted
- `404 Not Found`: user ID does not exist
- `409 Conflict`: duplicate email
- `422 Unprocessable Entity`: Pydantic validation failure

### 15. What would you improve for production?

- Hash passwords with Argon2 or bcrypt.
- Add authentication and authorization.
- Add connection pooling.
- Use Alembic migrations.
- Add tests, logging, and structured error handling.
- Use HTTPS and production deployment settings.
- Configure CORS for approved origins only.

### 16. What security issue exists?

Passwords are stored directly in MySQL and the API has no authentication. This project is for learning, so real credentials should not be used.

### 17. How would you add password hashing?

```python
from passlib.context import CryptContext

password_context = CryptContext(schemes=["argon2"], deprecated="auto")
hashed_password = password_context.hash(user.password)

cursor.execute(
    "INSERT INTO users (firstName, lastName, emailId, password) "
    "VALUES (%s, %s, %s, %s)",
    (user.firstName, user.lastName, str(user.emailId), hashed_password),
)
```

Use a password verification function rather than ordinary string equality.

### 18. How would you test this API?

Use FastAPI's `TestClient`, pytest, and a test database or mocked database connection. Test successful CRUD operations, invalid input, duplicate email, missing IDs, and partial updates.

## Common Python full-stack questions

### 19. What is Python?

Python is a high-level, interpreted, dynamically typed language with readable syntax and a large ecosystem. It supports object-oriented, procedural, and functional programming.

### 20. List versus tuple?

A list is mutable:

```python
items = [1, 2]
items.append(3)
```

A tuple is immutable:

```python
coordinates = (10, 20)
```

### 21. What are `*args` and `**kwargs`?

`*args` collects positional arguments and `**kwargs` collects named arguments:

```python
def example(*args, **kwargs):
    print(args)
    print(kwargs)

example(1, 2, label="numbers")
```

### 22. What is a dictionary?

A dictionary stores key-value pairs:

```python
user = {"id": 1, "name": "Ada"}
print(user["name"])
```

### 23. What is a lambda?

A lambda is a short anonymous function:

```python
double = lambda value: value * 2
```

Prefer named functions for complex logic.

### 24. Explain list comprehensions.

```python
squares = [number ** 2 for number in range(5)]
```

### 25. What are generators?

Generators produce values lazily using `yield`:

```python
def even_numbers(limit):
    for number in range(limit):
        if number % 2 == 0:
            yield number
```

They can reduce memory use for large sequences.

### 26. What is a decorator?

A decorator adds behavior to another function:

```python
def logger(function):
    def wrapper(*args, **kwargs):
        print("Calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper
```

FastAPI uses decorators such as `@app.get("/api/users")`.

### 27. What is the GIL?

The Global Interpreter Lock allows only one native thread to execute Python bytecode at a time in standard CPython. Threads can still help with blocking I/O, while multiprocessing or async I/O may be better for CPU-bound or concurrent I/O workloads.

### 28. Synchronous versus asynchronous code?

Synchronous code waits for an operation to finish. Asynchronous code yields control while waiting, allowing other tasks to proceed. FastAPI supports async routes, while the database calls in this project are currently synchronous.

### 29. What is a REST API?

REST uses resources and HTTP methods. This project represents users as `/api/users` and uses GET, POST, PATCH, and DELETE.

### 30. What is JSON?

JSON is a text format for structured data. JavaScript objects and Python dictionaries map closely to JSON objects.

### 31. What is CORS?

CORS controls which browser origins may call an API. It is needed when frontend and backend use different origins. This project uses the same origin, so browser CORS is not required for the current setup.

### 32. SQL versus MySQL?

SQL is a query language. MySQL is a relational database management system that implements SQL.

### 33. What is a primary key?

A primary key uniquely identifies every row. This project uses `id` as an integer auto-incrementing primary key.

### 34. What is a foreign key?

A foreign key refers to a primary key in another table and enforces relationships and referential integrity.

### 35. What is normalization?

Normalization organizes tables to reduce redundancy and improve consistency.

### 36. What are transactions?

A transaction is database work that must be committed or rolled back. This application commits after successful inserts, updates, and deletes.

### 37. Commit versus rollback?

`commit` saves a transaction's changes. `rollback` cancels uncommitted changes.

### 38. What is an index?

An index can improve lookup speed. It adds storage and write overhead. This project uses primary and unique indexes.

### 39. What is HTTP 422?

FastAPI/Pydantic uses `422 Unprocessable Entity` when request data does not satisfy validation rules.

### 40. What is dependency injection?

Dependency injection supplies objects or services to functions instead of constructing them internally. FastAPI uses it for reusable components such as database sessions and authenticated users.

### 41. What is a virtual environment?

A virtual environment isolates project dependencies from globally installed packages.

### 42. How do `pip` and `requirements.txt` relate?

`pip` installs Python packages. `requirements.txt` lists package names and versions:

```bash
python -m pip install -r requirements.txt
```

### 43. What is `try/except`?

It handles expected exceptions:

```python
try:
    result = 10 / 0
except ZeroDivisionError:
    result = None
```

### 44. What is `Optional`?

`Optional[str]` means a value may be a string or `None`:

```python
from typing import Optional

name: Optional[str] = None
```

### 45. What is object-oriented programming?

OOP organizes code around objects that combine data and behavior. Core concepts include encapsulation, inheritance, polymorphism, and abstraction.

### 46. What is a unit test?

A unit test verifies a small behavior in isolation:

```python
def test_double():
    assert double(3) == 6
```

### 47. What is Docker?

Docker packages an application and dependencies into containers. A deployment could run FastAPI and MySQL in separate containers.

### 48. What is CI/CD?

CI automatically builds and tests changes. CD delivers or deploys validated changes.

### 49. What is the Fetch API?

The Fetch API sends asynchronous HTTP requests from browser JavaScript:

```javascript
const response = await fetch("/api/users");
const users = await response.json();
```

### 50. What is DOM manipulation?

The Document Object Model represents HTML elements as objects. JavaScript can update text, attributes, styles, and event handling.

## Quick answer framework

For a project question:

1. State the feature or problem.
2. Explain the request/data flow.
3. Mention the relevant file and technology.
4. Discuss validation, errors, or security.
5. Describe one improvement you would make.

Example: "When a user creates a record, JavaScript sends JSON to `/api/users`. FastAPI validates it with Pydantic, MySQL performs a parameterized insert, and the frontend reloads the table. I would next hash passwords and add authentication."
