from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field

load_dotenv()

from config import MYSQL_CONFIG


class UserCreate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: EmailStr
    password: str = Field(min_length=6, max_length=255)


class UserUpdate(BaseModel):
    firstName: Optional[str] = Field(default=None, min_length=1, max_length=100)
    lastName: Optional[str] = Field(default=None, min_length=1, max_length=100)
    emailId: Optional[EmailStr] = None
    password: Optional[str] = Field(default=None, min_length=6, max_length=255)


def connect_mysql(include_database: bool = True):
    config = dict(MYSQL_CONFIG)
    if not include_database:
        config.pop("database", None)
    return mysql.connector.connect(**config)


def initialize_database() -> None:
    with connect_mysql(include_database=False) as connection:
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS crud_python")
        cursor.execute("USE crud_python")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT NOT NULL AUTO_INCREMENT,
                firstName VARCHAR(100) NOT NULL,
                lastName VARCHAR(100) NOT NULL,
                emailId VARCHAR(255) NOT NULL,
                password VARCHAR(255) NOT NULL,
                PRIMARY KEY (id),
                UNIQUE KEY uq_users_email (emailId)
            )
            """
        )
        cursor.close()
        connection.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="CRUD Python Users API",
    description="A simple FastAPI CRUD application for MySQL users",
    lifespan=lifespan,
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users")
def get_users():
    with connect_mysql() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstName, lastName, emailId FROM users ORDER BY id DESC"
        )
        users = cursor.fetchall()
        cursor.close()
        return users


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    try:
        with connect_mysql() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO users (firstName, lastName, emailId, password)
                VALUES (%s, %s, %s, %s)
                """,
                (user.firstName, user.lastName, str(user.emailId), user.password),
            )
            user_id = cursor.lastrowid
            connection.commit()
            cursor.close()
            return get_user_by_id(user_id)
    except mysql.connector.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from error


@app.patch("/api/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    updates = user.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update.",
        )

    fields = []
    values = []
    for field, value in updates.items():
        fields.append(f"{field} = %s")
        values.append(str(value) if field == "emailId" else value)

    try:
        with connect_mysql() as connection:
            cursor = connection.cursor()
            cursor.execute(
                f"UPDATE users SET {', '.join(fields)} WHERE id = %s",
                (*values, user_id),
            )
            if cursor.rowcount == 0:
                cursor.close()
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found.",
                )
            connection.commit()
            cursor.close()
            return get_user_by_id(user_id)
    except mysql.connector.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from error


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int):
    with connect_mysql() as connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            cursor.close()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        connection.commit()
        cursor.close()


def get_user_by_id(user_id: int):
    with connect_mysql() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstName, lastName, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
        cursor.close()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return user


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
