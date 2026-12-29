from main import app, connect_mysql


def get_db_connection():
    return connect_mysql()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
