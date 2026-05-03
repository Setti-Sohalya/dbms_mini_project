from flask import Flask
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

@app.route("/")
def check_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="SETTIsohalya@1234",
            database="project"
        )

        if conn.is_connected():
            print("✅ Connected to MySQL successfully!")  # shows in terminal
            return "✅ Connected to MySQL successfully!"
        else:
            print("❌ Connection failed.")
            return "❌ Connection failed."

    except Error as e:
        print(f"❌ Error: {e}")
        return f"❌ Error: {e}"

    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()
            print("🔒 Connection closed.")

if __name__ == "__main__":
    app.run(debug=True)
