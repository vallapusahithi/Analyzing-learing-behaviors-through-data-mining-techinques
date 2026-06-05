# Learning Behavior Analysis Using Data Mining Techniques

This project is a Flask web application for analyzing student learning behavior from CSV datasets. It supports authentication, dashboard analytics, Random Forest performance prediction, K-Means clustering support, dataset upload with retraining, and student prediction records.

## Features

- Student registration and login
- Student performance dashboard
- Random Forest classification for Excellent, Average, and Poor performance groups
- Analytics charts using Chart.js
- Dataset upload and model retraining
- Student records with saved prediction results
- Project documentation in `backend/docs/`

## Run Locally

```bash
pip install -r requirements.txt
cd backend
python train_model.py
python app.py
```

Open the Flask URL shown in the terminal, then register or log in.

## Required Dataset Columns

Uploaded CSV files must include:

- `gender`
- `math score`
- `reading score`
- `writing score`

Gender can be `male`/`female` or `1`/`0`.

## Project Document

The full project document is available at:

`backend/docs/Learning_Behavior_Analysis_Project_Documentation.docx`
