from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import mysql.connector
from mysql.connector import Error
import pickle
import os
from datetime import datetime
import re

app = Flask(__name__)
app.secret_key = 'bioshield_ai_secret_encryption_key' # Required for session storage

# Database configuration
db_config = {
    'host': '127.0.0.1',
    'port': 3307, # Running on port 3307 as configured in XAMPP
    'user': 'root',
    'password': 'root',
    'database': 'health_predictor'
}

# Global variable to hold the trained ML model
ml_model = None

def load_ml_model():
    """Load the trained Scikit-learn Random Forest model."""
    global ml_model
    model_path = 'models/model.pkl'
    if os.path.exists(model_path):
        try:
            with open(model_path, 'rb') as f:
                ml_model = pickle.load(f)
            print("Successfully loaded Scikit-learn model.")
        except Exception as e:
            print(f"Error loading model pickle: {e}")
    else:
        print(f"Warning: Model file not found at {model_path}. Running mock classifier.")

# Load the model at start
load_ml_model()

def get_db_connection():
    """Establish and return a database connection."""
    try:
        connection = mysql.connector.connect(**db_config)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

def validate_patient_data(data):
    """
    Validate patient inputs based on frontend/backend rules.
    Returns (bool, message)
    """
    full_name = data.get('full_name', '').strip()
    dob_str = data.get('dob', '').strip()
    email = data.get('email', '').strip()
    glucose_str = data.get('glucose', '')
    haemoglobin_str = data.get('haemoglobin', '')
    cholesterol_str = data.get('cholesterol', '')
    
    # 1. Full name validation
    if not full_name or len(full_name) < 3:
        return False, "Full Name must be at least 3 characters long."
        
    # 2. DOB validation (not in future)
    if not dob_str:
        return False, "Date of Birth is required."
    try:
        dob_date = datetime.strptime(dob_str, '%Y-%m-%d').date()
        if dob_date > datetime.today().date():
            return False, "Date of Birth cannot be in the future."
    except ValueError:
        return False, "Invalid Date of Birth format. Use YYYY-MM-DD."
        
    # 3. Email validation
    email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not email or not re.match(email_regex, email):
        return False, "Please enter a valid Email Address."
        
    # 4. Blood test numeric and non-negative validation
    try:
        glucose = float(glucose_str)
        haemoglobin = float(haemoglobin_str)
        cholesterol = float(cholesterol_str)
        
        if glucose < 0 or haemoglobin < 0 or cholesterol < 0:
            return False, "Blood test values cannot be negative."
    except (ValueError, TypeError):
        return False, "Blood test values must be numeric only."
        
    return True, "Success"

def make_prediction(glucose, haemoglobin, cholesterol):
    """
    Generate dynamic remarks using loaded ML model or fallback heuristic.
    Returns: string (Remarks)
    """
    global ml_model
    
    # Check if Scikit-learn model is loaded
    if ml_model is not None:
        try:
            # Features input array: [[glucose, haemoglobin, cholesterol]]
            features = [[float(glucose), float(haemoglobin), float(cholesterol)]]
            pred_class = int(ml_model.predict(features)[0])
            
            # Map predictions class to remarks
            if pred_class == 1:
                return "High Diabetes Risk"
            elif pred_class == 2:
                return "Possible Anaemia"
            elif pred_class == 3:
                return "High Cholesterol Risk"
            else:
                return "Low Health Risk (Healthy)"
        except Exception as e:
            print(f"Error executing Scikit-learn prediction: {e}")
            
    # Fallback heuristic classifier (if pickle loading fails)
    g = float(glucose)
    h = float(haemoglobin)
    c = float(cholesterol)
    
    if g >= 140:
        return "High Diabetes Risk"
    elif h < 11.0:
        return "Possible Anaemia"
    elif c >= 240:
        return "High Cholesterol Risk"
    else:
        return "Low Health Risk (Healthy)"


# ==================== AUTHENTICATION MIDDLEWARE ====================

def is_logged_in():
    """Check if the user is authenticated in the current session."""
    return 'user_email' in session


# ==================== WEB ROUTES & CONTROLLERS ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """GET: Render login.html. POST: Check credentials and establish session."""
    if is_logged_in():
        return redirect(url_for('index'))
        
    if request.method == 'GET':
        return render_template('login.html')
        
    elif request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        # Professional standard demo credentials
        if email == 'admin@hospital.com' and password == 'admin123':
            session['user_email'] = email
            session['user_role'] = 'Administrator'
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Invalid Email or Password. Please try again.")

@app.route('/logout')
def logout():
    """Clear session and redirect to login."""
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def index():
    """Render the dashboard overview with summary metrics."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    connection = get_db_connection()
    records = []
    stats = {
        'total': 0,
        'high_risk': 0,
        'low_risk': 0,
        'avg_glucose': 0,
        'avg_haemoglobin': 0,
        'avg_cholesterol': 0
    }
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            # Fetch recent 5 records for recent table
            cursor.execute("SELECT * FROM patients ORDER BY created_at DESC LIMIT 5")
            records = cursor.fetchall()
            
            # Calculate summary stats
            cursor.execute("SELECT COUNT(*) as total FROM patients")
            stats['total'] = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as high_risk FROM patients WHERE remarks != 'Low Health Risk (Healthy)'")
            stats['high_risk'] = cursor.fetchone()['high_risk']
            
            stats['low_risk'] = max(0, stats['total'] - stats['high_risk'])
            
            # Average parameters
            cursor.execute("SELECT AVG(glucose) as avg_g, AVG(haemoglobin) as avg_h, AVG(cholesterol) as avg_c FROM patients")
            avg_row = cursor.fetchone()
            if avg_row and stats['total'] > 0:
                stats['avg_glucose'] = round(avg_row['avg_g'] or 0, 1)
                stats['avg_haemoglobin'] = round(avg_row['avg_h'] or 0, 1)
                stats['avg_cholesterol'] = round(avg_row['avg_c'] or 0, 1)
                
            cursor.close()
        except Error as e:
            print(f"Error fetching stats: {e}")
        finally:
            connection.close()
            
    return render_template('index.html', records=records, stats=stats)

@app.route('/predict', methods=['POST'])
def predict():
    """AI Prediction Route - generates dynamic remarks and returns JSON."""
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form
            
        is_valid, msg = validate_patient_data(data)
        if not is_valid:
            return jsonify({'success': False, 'error': msg}), 400
            
        glucose = float(data['glucose'])
        haemoglobin = float(data['haemoglobin'])
        cholesterol = float(data['cholesterol'])
        
        remarks = make_prediction(glucose, haemoglobin, cholesterol)
        
        return jsonify({
            'success': True,
            'remarks': remarks
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/patients/add', methods=['GET', 'POST'])
def add_patient():
    """GET: Render add_patient.html. POST: Execute prediction, save in MySQL and redirect."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    if request.method == 'GET':
        return render_template('add_patient.html')
        
    elif request.method == 'POST':
        # Handles both JSON and Form submission
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form
            
        is_valid, msg = validate_patient_data(data)
        if not is_valid:
            if request.is_json:
                return jsonify({'success': False, 'error': msg}), 400
            return render_template('add_patient.html', error=msg, data=data)
            
        full_name = data.get('full_name').strip()
        dob = data.get('dob').strip()
        email = data.get('email').strip()
        glucose = float(data.get('glucose'))
        haemoglobin = float(data.get('haemoglobin'))
        cholesterol = float(data.get('cholesterol'))
        
        # Calculate AI ML Remarks
        remarks = make_prediction(glucose, haemoglobin, cholesterol)
        
        # Database Create
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                query = """
                    INSERT INTO patients 
                    (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(query, (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks))
                connection.commit()
                cursor.close()
            except Error as e:
                print(f"Error saving to database: {e}")
                if request.is_json:
                    return jsonify({'success': False, 'error': f"Database error: {e}"}), 500
                return render_template('add_patient.html', error=f"Database error: {e}", data=data)
            finally:
                connection.close()
        else:
            if request.is_json:
                return jsonify({'success': False, 'error': "Database connection failed."}), 500
            return render_template('add_patient.html', error="Database connection failed.", data=data)
            
        if request.is_json:
            return jsonify({'success': True, 'remarks': remarks})
        return redirect(url_for('patients_list'))

@app.route('/patients')
def patients_list():
    """Render records.html and list all patient records with search."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    search_query = request.args.get('search', '').strip()
    connection = get_db_connection()
    records = []
    
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            if search_query:
                query = """
                    SELECT * FROM patients 
                    WHERE full_name LIKE %s OR email LIKE %s OR remarks LIKE %s
                    ORDER BY created_at DESC
                """
                like_expr = f"%{search_query}%"
                cursor.execute(query, (like_expr, like_expr, like_expr))
            else:
                cursor.execute("SELECT * FROM patients ORDER BY created_at DESC")
                
            records = cursor.fetchall()
            cursor.close()
        except Error as e:
            print(f"Error reading patients: {e}")
        finally:
            connection.close()
            
    return render_template('records.html', records=records, search_query=search_query)

@app.route('/patients/<int:id>')
def patient_details(id):
    """GET: Render patient_details.html showing detailed demographics and analytics."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    connection = get_db_connection()
    if not connection:
        return "Database Connection Failed", 500
        
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients WHERE id = %s", (id,))
        record = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if not record:
            return "Patient Profile Not Found", 404
            
        return render_template('patient_details.html', record=record)
    except Error as e:
        print(f"Error fetching patient details: {e}")
        return f"Database Error: {e}", 500

@app.route('/patients/update/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):
    """GET: Render edit_patient.html pre-populated. POST: Update database."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    connection = get_db_connection()
    if not connection:
        return "Database Connection Failed", 500
        
    try:
        cursor = connection.cursor(dictionary=True)
        
        if request.method == 'GET':
            cursor.execute("SELECT * FROM patients WHERE id = %s", (id,))
            record = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if not record:
                return "Patient Record Not Found", 404
                
            return render_template('edit_patient.html', record=record)
            
        elif request.method == 'POST':
            data = request.form
            is_valid, msg = validate_patient_data(data)
            if not is_valid:
                # Retrieve record again to render edit form safely with error
                cursor.execute("SELECT * FROM patients WHERE id = %s", (id,))
                record = cursor.fetchone()
                cursor.close()
                connection.close()
                return render_template('edit_patient.html', record=record, error=msg)
                
            full_name = data.get('full_name').strip()
            dob = data.get('dob').strip()
            email = data.get('email').strip()
            glucose = float(data.get('glucose'))
            haemoglobin = float(data.get('haemoglobin'))
            cholesterol = float(data.get('cholesterol'))
            
            # Recalculate remarks
            remarks = make_prediction(glucose, haemoglobin, cholesterol)
            
            query = """
                UPDATE patients SET
                    full_name = %s, dob = %s, email = %s, glucose = %s, haemoglobin = %s, cholesterol = %s, remarks = %s
                WHERE id = %s
            """
            cursor.execute(query, (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks, id))
            connection.commit()
            cursor.close()
            connection.close()
            return redirect(url_for('patients_list'))
            
    except Error as e:
        print(f"Error updating patient: {e}")
        return f"Database Error: {e}", 500

@app.route('/patients/delete/<int:id>', methods=['POST', 'DELETE'])
def delete_patient(id):
    """DELETE / POST: Delete specific patient record."""
    if not is_logged_in():
        return redirect(url_for('login'))
        
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM patients WHERE id = %s", (id,))
            connection.commit()
            cursor.close()
        except Error as e:
            print(f"Error deleting record: {e}")
        finally:
            connection.close()
            
    if request.method == 'DELETE' or request.is_json:
        return jsonify({'success': True})
    return redirect(url_for('patients_list'))

@app.route('/api/records')
def api_records():
    """Retrieve historical prediction data as JSON for charting."""
    connection = get_db_connection()
    records = []
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT id, full_name, glucose, haemoglobin, cholesterol, remarks, created_at FROM patients ORDER BY created_at ASC")
            records = cursor.fetchall()
            cursor.close()
        except Error as e:
            print(f"Error fetching api data: {e}")
        finally:
            connection.close()
    return jsonify(records)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
