import mysql.connector
print("🚀 Starting MySQL test...")

try:
    conn = mysql.connector.connect(
        host='127.0.0.1',
        user='root',
        password='SETTIsohalya@1234',
        database='project',
        auth_plugin='mysql_native_password',  # <-- important line
        connection_timeout=10                # avoid hanging forever
    )
    print("✅ Connected successfully!")
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES;")
    print("📋 Tables:", cursor.fetchall())
    conn.close()

except mysql.connector.Error as err:
    print("❌ MySQL connection failed:")
    print(err)




