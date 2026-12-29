from app import get_db_connection


connection = get_db_connection()

if connection.is_connected():
    print("MySQL Connected Successfully!")

    cursor = connection.cursor()

    cursor.execute("SELECT DATABASE()")
    print("Current Database:", cursor.fetchone())

    cursor.execute("SELECT COUNT(*) FROM users")
    print("Total Users:", cursor.fetchone()[0])

    cursor.close()
    connection.close()
