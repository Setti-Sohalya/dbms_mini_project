from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import uuid
import mysql.connector
from flask_cors import CORS
import random
import string

app = Flask(__name__)
CORS(app)

# ✅ Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:SETTIsohalya%401234@localhost/project"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# ✅ MODELS (corrected to match your actual MySQL schema)
class Employee(db.Model):
    __tablename__ = 'employee'
    emp_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    designation = db.Column(db.String(100))
    contact_no = db.Column(db.String(100))
    license_no = db.Column(db.String(100))
    join_date = db.Column(db.String(100))
    salary = db.Column(db.Float)


class Vehicle(db.Model):
    __tablename__ = 'vehicle'
    vehicle_id = db.Column(db.String(10), primary_key=True)  # Changed from Integer → String (matches DB)
    vehicle_type = db.Column(db.String(50))
    driver_id = db.Column(db.Integer, db.ForeignKey('employee.emp_id'))
    status = db.Column(db.String(100))
    vehicle_capacity = db.Column(db.Integer)
    routes = db.relationship('Route', back_populates='vehicle')


class Route(db.Model):
    __tablename__ = 'route'
    route_id = db.Column(db.String(10), primary_key=True)  # ✅ Changed from Integer → String (matches DB)
    route_name = db.Column(db.String(100))
    start_point = db.Column(db.String(100))
    end_point = db.Column(db.String(100))
    total_distance = db.Column(db.Float)
    vehicle_id = db.Column(db.String(10), db.ForeignKey('vehicle.vehicle_id'))
    vehicle = db.relationship('Vehicle', back_populates='routes')


class Passenger(db.Model):
    __tablename__ = 'passenger'
    user_id = db.Column(db.String(20), primary_key=True)  # ✅ Changed to String (matches your frontend)
    name = db.Column(db.String(100))
    role = db.Column(db.String(100))
    contact_no = db.Column(db.String(15))
    address = db.Column(db.String(50))


# ✅ ROUTES
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register')
def register_page():
    routes = Route.query.all()
    return render_template('register.html', routes=routes)
@app.route('/payment/<reg_id>')
def payment_form(reg_id):
    return render_template('payment.html', reg_id=reg_id)



@app.route('/payment')
def payment_page():
    return render_template('payment.html')
@app.route('/crew')
def crew():
    employees = Employee.query.all()
    return render_template('employees.html', employees=employees)
# ✅ API: Register Passenger + Create Transport Registration
@app.route('/api/register', methods=['POST'])
def register_user():
    data = request.get_json()
    print("📩 Received data:", data)

    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='SETTIsohalya@1234',
            database='project'
        )
        cursor = conn.cursor()

        # ✅ Insert passenger
        sql_passenger = """
            INSERT INTO passenger (user_id, name, role, contact_no, address)
            VALUES (%s, %s, %s, %s, %s)
        """
        values_passenger = (
            data.get('user_id'),
            data.get('name'),
            data.get('role'),
            data.get('contact_no'),
            data.get('address')
        )
        cursor.execute(sql_passenger, values_passenger)

        # ✅ Generate reg_id
        reg_id = "REG-" + str(uuid.uuid4())[:5]

        # ✅ Get route_id (ensure it exists)
        route_id = data.get("route_id")
        if not route_id:
            # Default fallback route
            route_id = "R101"
        else:
            # Validate route_id exists
            cursor.execute("SELECT route_id FROM route WHERE route_id = %s", (route_id,))
            if cursor.fetchone() is None:
                print(f"⚠️ Invalid route_id {route_id}, defaulting to R101")
                route_id = "R101"

        # ✅ Example transport registration insert
        start_date = "2025-11-01"
        end_date = "2026-11-01"

        sql_reg = """
            INSERT INTO transportregistration (reg_id, user_id, route_id, start_date, end_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        values_reg = (reg_id, data.get('user_id'), route_id, start_date, end_date)
        cursor.execute(sql_reg, values_reg)

        conn.commit()
        print(f"✅ Passenger {data.get('user_id')} registered with {reg_id} (route: {route_id})")

        return jsonify({
    "success": True,
    "message": f"Registration successful for route {route_id}",
    "reg_id": reg_id,
    "redirect_url": f"/payment/{reg_id}"
}), 200


    except Exception as e:
        print("❌ Database error:", e)
        conn.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()


# ✅ API: Process Payment
@app.route('/api/payment', methods=['POST'])
def make_payment():
    data = request.get_json()
    print("💳 Payment received:", data)

    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='SETTIsohalya@1234',
            database='project'
        )
        cursor = conn.cursor()

        

# Generate payment_id like PAY-A1B2C3D4 (always 9 chars)
        payment_id = "PAY-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

        reg_id = data.get("reg_id")
        amount = data.get("amount")
        payment_mode = data.get("payment_mode")
        payment_date = "2025-11-01"

        sql = """
            INSERT INTO payment (payment_id, reg_id, amount, payment_date, payment_mode)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (payment_id, reg_id, amount, payment_date, payment_mode))
        conn.commit()

        print(f"✅ Payment {payment_id} recorded for {reg_id}")
        return jsonify({"success": True, "payment_id": payment_id}), 200

    except Exception as e:
        print("❌ Payment error:", e)
        conn.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

# ✅ API: Fetch Passenger Details by User ID
@app.route('/api/passenger/<user_id>', methods=['GET'])
def get_passenger_details(user_id):
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='SETTIsohalya@1234',
            database='project'
        )
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT * FROM view_passenger_details
            WHERE reg_id IN (
                SELECT reg_id FROM transportregistration WHERE user_id = %s
            )
        """
        cursor.execute(query, (user_id,))
        result = cursor.fetchall()

        if not result:
            return jsonify({"success": False, "message": "No records found for this User ID"}), 404

        return jsonify({"success": True, "data": result}), 200

    except Exception as e:
        print("❌ Error fetching passenger details:", e)
        return jsonify({"success": False, "error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

@app.route('/crew-details')
def crew_details():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='SETTIsohalya@1234',
        database='project'
    )
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT 
    e.emp_id,
    e.name AS employee_name,
    e.designation,
    e.contact_no,
    v.vehicle_id,
    v.vehicle_type,
    v.status,
    v.vehicle_capacity,
    r.route_id,
    r.route_name,
    r.start_point,
    r.end_point
FROM employee e
LEFT JOIN vehicle v ON e.emp_id = v.emp_id
LEFT JOIN route r ON v.vehicle_id = r.vehicle_id
GROUP BY 
    e.emp_id,
    e.name,
    e.designation,
    e.contact_no,
    v.vehicle_id,
    v.vehicle_type,
    v.status,
    v.vehicle_capacity,
    r.route_id,
    r.route_name,
    r.start_point,
    r.end_point
ORDER BY e.emp_id;

    """

    cursor.execute(query)
    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('crew_details.html', data=data)



@app.route('/crew')
def crew_page():
    return render_template("crew.html")
@app.route('/passenger')
def passenger_details_page():
    return render_template('passenger_details.html')
if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)







