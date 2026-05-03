import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SETTIsohalya@1234",
        database="project"
    )
    if conn.is_connected():
        print("✅ Database connected successfully!")
    conn.close()
except mysql.connector.Error as e:
    print(f"❌ Database error: {e}")
