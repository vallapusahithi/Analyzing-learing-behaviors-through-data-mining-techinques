import os

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'student_data.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'static', 'student_clusters.png')

df = pd.read_csv(DATASET_PATH)
X = df[['math score', 'reading score']]

kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
kmeans.fit(X)

df['cluster'] = kmeans.labels_

plt.figure(figsize=(8, 5))
plt.scatter(df['math score'], df['reading score'], c=df['cluster'], cmap='viridis')
plt.xlabel("Math Score")
plt.ylabel("Reading Score")
plt.title("Student Clusters")
plt.tight_layout()
plt.savefig(OUTPUT_PATH)
print(f"Cluster chart saved to {OUTPUT_PATH}")
