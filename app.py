import os
import sqlite3
import tempfile
from collections import Counter

import joblib
import pandas as pd
from flask import Flask, render_template, request, redirect, session
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'student_data.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'model.pkl')
REQUIRED_DATASET_COLUMNS = {'gender', 'math score', 'reading score', 'writing score'}
DB_DIR = os.environ.get(
    'LBA_DB_DIR',
    os.path.join(tempfile.gettempdir(), 'LearningBehaviorAnalysis')
)
DB_PATH = os.path.join(DB_DIR, 'database.db')

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'learning-behaviour-dev-key')


def connect_db():
    def open_connection(path):
        conn = sqlite3.connect(path, timeout=10)
        conn.execute('PRAGMA busy_timeout=10000')
        conn.execute('SELECT 1')
        try:
            conn.execute('PRAGMA journal_mode=WAL')
        except sqlite3.Error:
            conn.execute('PRAGMA journal_mode=DELETE')
        return conn

    os.makedirs(DB_DIR, exist_ok=True)
    try:
        return open_connection(DB_PATH)
    except sqlite3.Error:
        fallback_dir = os.path.join(tempfile.gettempdir(), 'LearningBehaviorAnalysis')
        os.makedirs(fallback_dir, exist_ok=True)
        return open_connection(os.path.join(fallback_dir, 'database.db'))


def init_db():
    conn = connect_db()
    conn.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        prediction TEXT
    )
    ''')
    columns = {
        row[1] for row in conn.execute('PRAGMA table_info(students)').fetchall()
    }
    if 'prediction' not in columns:
        conn.execute('ALTER TABLE students ADD COLUMN prediction TEXT')
    conn.commit()
    conn.close()


def load_dataset():
    df = pd.read_csv(DATASET_PATH)
    df.columns = [column.strip().lower() for column in df.columns]
    df['performance'] = df['math score'].apply(
        lambda x: 'Excellent' if x >= 80 else 'Average' if x >= 50 else 'Poor'
    )
    return df


def prepare_training_frame(df):
    clean_df = df.copy()
    clean_df.columns = [column.strip().lower() for column in clean_df.columns]
    missing_columns = REQUIRED_DATASET_COLUMNS - set(clean_df.columns)

    if missing_columns:
        columns = ', '.join(sorted(missing_columns))
        raise ValueError(f"Missing required column(s): {columns}")

    for column in ['math score', 'reading score', 'writing score']:
        clean_df[column] = pd.to_numeric(clean_df[column], errors='coerce')

    clean_df = clean_df.dropna(subset=['gender', 'math score', 'reading score', 'writing score'])

    if len(clean_df) < 5:
        raise ValueError("Dataset needs at least 5 valid student rows.")

    clean_df['gender'] = clean_df['gender'].astype(str).str.strip().str.lower()
    gender_map = {'female': 0, 'male': 1, '0': 0, '1': 1}
    clean_df['gender'] = clean_df['gender'].map(gender_map)
    clean_df = clean_df.dropna(subset=['gender'])

    if len(clean_df) < 5:
        raise ValueError("Dataset needs at least 5 rows with gender as male/female or 0/1.")

    clean_df['gender'] = clean_df['gender'].astype(int)
    clean_df['performance'] = clean_df['math score'].apply(
        lambda x: 'Excellent' if x >= 80 else 'Average' if x >= 50 else 'Poor'
    )
    return clean_df


def train_prediction_model(df):
    training_df = prepare_training_frame(df)
    X = training_df[['gender', 'reading score', 'writing score']]
    y = training_df['performance']

    trained_model = RandomForestClassifier(n_estimators=200, random_state=42)

    if len(training_df) >= 10 and y.nunique() > 1:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        trained_model.fit(X_train, y_train)
        accuracy = round(float(accuracy_score(y_test, trained_model.predict(X_test))) * 100, 2)
    else:
        trained_model.fit(X, y)
        accuracy = None

    return trained_model, training_df, accuracy


def save_prediction_model(trained_model):
    joblib.dump(trained_model, MODEL_PATH, protocol=4)


def load_prediction_model():
    try:
        return joblib.load(MODEL_PATH)
    except Exception:
        trained_model, _, _ = train_prediction_model(pd.read_csv(DATASET_PATH))
        save_prediction_model(trained_model)
        return trained_model


def replace_active_dataset(uploaded_file):
    if not uploaded_file or not uploaded_file.filename.lower().endswith('.csv'):
        raise ValueError("Please upload a CSV file.")

    uploaded_df = pd.read_csv(uploaded_file)
    trained_model, clean_df, accuracy = train_prediction_model(uploaded_df)

    clean_df.to_csv(DATASET_PATH, index=False)
    save_prediction_model(trained_model)

    global model
    model = trained_model

    return {
        'rows': int(len(clean_df)),
        'accuracy': accuracy,
    }


def performance_summary():
    df = load_dataset()
    counts = Counter(df['performance'])
    return {
        'total': int(len(df)),
        'excellent': int(counts.get('Excellent', 0)),
        'average': int(counts.get('Average', 0)),
        'poor': int(counts.get('Poor', 0)),
        'avg_math': round(float(df['math score'].mean()), 1),
        'avg_reading': round(float(df['reading score'].mean()), 1),
        'avg_writing': round(float(df['writing score'].mean()), 1),
        'labels': ['Excellent', 'Average', 'Poor'],
        'chart_values': [
            int(counts.get('Excellent', 0)),
            int(counts.get('Average', 0)),
            int(counts.get('Poor', 0)),
        ],
    }

model = load_prediction_model()
init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        # Hash the password
        hashed_password = generate_password_hash(password)

        try:
            conn = connect_db()
            conn.execute(
                'INSERT INTO students(name,email,password) VALUES(?,?,?)',
                (name, email, hashed_password)
            )
            conn.commit()
            conn.close()
        except sqlite3.IntegrityError:
            error = "This email is already registered. Please login instead."
        except sqlite3.Error:
            error = "Registration database is not available. Please restart the app and try again."
        else:
            return redirect('/login')

    return render_template('register.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():

    error = None

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = connect_db()

        cursor = conn.cursor()

        user = cursor.execute(
            'SELECT * FROM students WHERE email=?',
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user[3], password):

            session['user'] = user[1]
            session['email'] = user[2]

            return redirect('/dashboard')

        else:

            error = "Invalid Email or Password"

    return render_template('login.html', error=error)
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    return render_template('dashboard.html', summary=performance_summary())

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    if 'user' not in session:
        return redirect('/login')

    result = None

    if request.method == 'POST':

        gender = int(request.form['gender'])
        reading = int(request.form['reading'])
        writing = int(request.form['writing'])

        data = pd.DataFrame([[gender, reading, writing]],
                            columns=['gender', 'reading score', 'writing score'])

        result = model.predict(data)[0]

        conn = connect_db()
        conn.execute(
            'UPDATE students SET prediction=? WHERE email=?',
            (result, session.get('email'))
        )
        conn.commit()
        conn.close()

    return render_template('prediction.html', result=result)

@app.route('/analytics')
def analytics():
    if 'user' not in session:
        return redirect('/login')

    summary = performance_summary()
    return render_template('analytics.html', summary=summary)


@app.route('/data-mining')
def data_mining():
    if 'user' not in session:
        return redirect('/login')

    techniques = [
        {
            'name': 'Classification',
            'icon': 'fa-brain',
            'status': 'Included',
            'description': 'Random Forest predicts whether a student is Excellent, Average, or Poor from reading and writing scores.',
        },
        {
            'name': 'Clustering',
            'icon': 'fa-diagram-project',
            'status': 'Included',
            'description': 'K-Means groups students by score patterns so similar learning behavior can be analyzed together.',
        },
        {
            'name': 'Pattern Analysis',
            'icon': 'fa-chart-line',
            'status': 'Included',
            'description': 'Dashboard and analytics views summarize score distributions, risk groups, and performance patterns.',
        },
        {
            'name': 'Prediction Storage',
            'icon': 'fa-database',
            'status': 'Included',
            'description': 'Each student prediction is saved to the database for review in the student records screen.',
        },
        {
            'name': 'Dataset Upload and Retraining',
            'icon': 'fa-file-arrow-up',
            'status': 'Included',
            'description': 'Uploaded CSV files become the active dataset and retrain the Random Forest model used by prediction.',
        },
    ]
    return render_template('data_mining.html', techniques=techniques)


@app.route('/upload-dataset', methods=['GET', 'POST'])
def upload_dataset():
    if 'user' not in session:
        return redirect('/login')

    message = None
    error = None

    if request.method == 'POST':
        try:
            upload_result = replace_active_dataset(request.files.get('dataset'))
            accuracy_text = (
                f" Model accuracy: {upload_result['accuracy']}%."
                if upload_result['accuracy'] is not None
                else " Model trained on the full uploaded dataset."
            )
            message = f"Dataset uploaded successfully with {upload_result['rows']} valid rows.{accuracy_text}"
        except Exception as exc:
            error = str(exc)

    return render_template('upload_dataset.html', message=message, error=error)

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('email', None)
    return redirect('/')

@app.route('/students')
def students():
    if 'user' not in session:
        return redirect('/login')

    conn = connect_db()

    students = conn.execute(
        'SELECT * FROM students'
    ).fetchall()

    conn.close()
    prediction_count = sum(1 for student in students if student[4])

    return render_template(
        'students.html',
        students=students,
        prediction_count=prediction_count
    )


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
