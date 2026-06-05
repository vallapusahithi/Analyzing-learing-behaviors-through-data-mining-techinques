import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'student_data.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'model.pkl')

df = pd.read_csv(DATASET_PATH)

df['performance'] = df['math score'].apply(

    lambda x:
    'Excellent' if x >= 80 else
    'Average' if x >= 50 else
    'Poor'
)

le_gender = LabelEncoder()

df['gender'] = le_gender.fit_transform(df['gender'])

X = df[['gender', 'reading score', 'writing score']]

y = df['performance']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train,y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test,predictions)

print("Accuracy:", accuracy)

joblib.dump(model, MODEL_PATH, protocol=4)
