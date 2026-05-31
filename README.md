# BioShield AI — Predictive Health Assessment Platform

BioShield AI is a state-of-the-art predictive healthcare application that allows medical professionals to record patient diagnostics, calculate metabolic and cardiovascular risks using a custom Scikit-Learn Machine Learning classifier, and manage records through a fully integrated Bootstrap 5 CRUD interface and MySQL database.

---

## 🚀 Key Features

* **AI-Powered Diagnostics**: Integrates a trained Scikit-Learn `RandomForestClassifier` loaded directly in Flask to forecast risks based on glucose, haemoglobin, and cholesterol levels.
* **Full CRUD Operations**: Create, read, update, and delete patient records dynamically.
* **Modern UI Dashboard**: Premium **Blue, White, and Light Gray** medical theme built on Bootstrap 5 and Outfit/Plus Jakarta Sans typography.
* **Analytics Trend Charting**: Responsive **Chart.js** integration visualizing historical diagnostic parameter averages.
* **Client-Side CSV Exporter**: Instantly export and download all patient diagnostic logs as a clean, formatted CSV document.
* **Asynchronous AJAX Profiler**: Submits data and retrieves ML predictions on-the-fly with a clean loading spinner, avoiding page refreshes.
* **Double-Layer Validation**: Rigid data validation (Email regex verification, DOB future limits check, non-negative numeric blood tests) executed on both client-side and server-side.

---

## 🛠️ Technology Stack

* **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript (ES6), Chart.js
* **Backend**: Python Flask
* **Database**: MariaDB / MySQL
* **AI/ML Engine**: Scikit-Learn, Pandas, NumPy, Pickle
* **Testing & Tools**: Postman, Git

---

## 📂 Project Directory Structure

```plaintext
health-predictor/
│
├── app.py                      # Main Flask application and CRUD controllers
├── requirements.txt            # Python packages list
├── schema.sql                  # MySQL database schema setup script
├── README.md                   # Repository documentation
│
├── models/
│   ├── train_model.py          # Script generating synthetic data and training RandomForest model
│   └── model.pkl               # Serialized/pickled trained Scikit-Learn ML classifier
│
├── static/
│   ├── css/
│   │   └── style.css           # Custom medical-theme dashboard CSS
│   └── js/
│       └── script.js           # AJAX handlers, spinners, and form validation
│
└── templates/
    ├── index.html              # Main dashboard overview
    ├── add_patient.html        # AI diagnostic form
    ├── edit_patient.html       # Record update panel
    └── records.html            # Searchable records table and CSV exporter
```

---

## 🔧 Installation & Local Setup

### Prerequisites
* Python 3.8+ installed.
* XAMPP (Apache + MySQL/MariaDB) installed and active.

### Step 1: Clone and Set Up Workspace
Place the project folder inside your XAMPP server path:
```bash
c:\xampp\htdocs\health-predictor
```

### Step 2: Database Initialization
1. Ensure MySQL is active in your XAMPP Control Panel.
2. The server is configured to run on port `3307` with user `root` and password `root` (matching XAMPP's defaults). You can adjust this in `app.py`'s `db_config` block.
3. Import the database schema:
```bash
c:\xampp\mysql\bin\mysql.exe --port=3307 -u root -proot < schema.sql
```

### Step 3: Set Up Python Virtual Environment
Navigate to the directory and activate the virtual environment:
```bash
cd c:\xampp\htdocs\health-predictor
python -m venv venv
venv\Scripts\activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Train the AI/ML Classifier
Generate the synthetic clinical dataset and compile/save the machine learning model:
```bash
python models/train_model.py
```

### Step 6: Start the Server
```bash
python app.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser!

---

## 🧠 AI/ML Prediction Logic

The machine learning model uses a `RandomForestClassifier` trained on fasting glucose (mg/dL), haemoglobin (g/dL), and cholesterol (mg/dL) distributions:
* **Outcome Class 0**: Low Health Risk (Healthy)
* **Outcome Class 1**: High Diabetes Risk
* **Outcome Class 2**: Possible Anaemia
* **Outcome Class 3**: High Cholesterol Risk

---

## 🔐 Demo Credentials
To login and access the clinical dashboard during local assessment, use the following credentials:
* **Administrator Email**: `admin@hospital.com`
* **Password**: `admin123`

---

## 🧪 Sample Clinical Test Cases

Use these values to verify the machine learning model predictions:

| Full Name | Date of Birth | Email Address | Glucose (mg/dL) | Haemoglobin (g/dL) | Cholesterol (mg/dL) | Expected ML Outcome / Remarks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **John Doe** | 1985-05-12 | john.doe@email.com | `90` | `14.5` | `180` | **Low Health Risk (Healthy)** |
| **Jane Smith** | 1992-09-22 | jane.smith@email.com | `165` | `15.0` | `190` | **High Diabetes Risk** |
| **Robert Johnson** | 1978-01-30 | bob.johnson@email.com | `95` | `8.5` | `185` | **Possible Anaemia** |
| **Emily Davis** | 1990-11-15 | emily.davis@email.com | `100` | `13.5` | `265` | **High Cholesterol Risk** |

---

## 📡 API Endpoints & Testing Examples

The application exposes the following REST API endpoints:

| Method | Endpoint | Description | Request Body Format | Authentication |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/login` | Authenticates administrator and creates session | URL Encoded Form | None |
| `GET` | `/patients` | Retrieves patients records archive dashboard | Query Params | Session Cookie |
| `GET` | `/patients/<id>` | Retrieves specific patient details profile | None | Session Cookie |
| `POST` | `/patients/add` | Validates, predicts remarks, and inserts record | JSON or Form | Session Cookie |
| `POST` | `/patients/update/<id>` | Modifies existing patient record | Form | Session Cookie |
| `POST`/`DELETE` | `/patients/delete/<id>`| Purges patient record | None | Session Cookie |
| `POST` | `/predict` | Predicts diagnostics class dynamically | JSON | None |

### Test /predict API Endpoint with cURL
You can query the prediction model directly using `cURL` (no login required):
```bash
curl -X POST http://127.0.0.1:5000/predict \
     -H "Content-Type: application/json" \
     -d "{\"full_name\":\"Test Patient\",\"dob\":\"1995-04-10\",\"email\":\"test@patient.com\",\"glucose\":160.0,\"haemoglobin\":15.0,\"cholesterol\":180.0}"
```
**Expected Response:**
```json
{
  "remarks": "High Diabetes Risk",
  "success": true
}
```

---

## 📦 GitHub Hygiene & Deployment Best Practices

Follow these steps before pushing your code to Git/GitHub:

1. **Keep Secrets Out of Version Control**:
   Never commit your database passwords or session keys directly to GitHub. In production:
   - Create a `.env` file containing environmental variables:
     ```env
     FLASK_SECRET_KEY=your_production_secure_key
     DB_HOST=127.0.0.1
     DB_PORT=3307
     DB_USER=root
     DB_PASSWORD=root
     DB_NAME=health_predictor
     ```
   - Standard `.gitignore` has been provided to automatically exclude your `.env`, SQLite databases (`*.db`), virtual environment (`venv/`), and compiled python files (`*.pyc`).

2. **Clean Project History & Commit Guidelines**:
   Run the following commands to commit cleanly:
   ```bash
   git init
   git add .
   git commit -m "feat: implement clinical health predictor dashboard with scikit-learn models and full CRUD"
   ```

3. **Link to GitHub & Push**:
   Create a new blank repository on GitHub (do not initialize with README or license) and run:
   ```bash
   git remote add origin https://github.com/your-username/health-predictor.git
   git branch -M main
   git push -u origin main
   ```

---

## 📄 License
Distributed under the MIT License.
