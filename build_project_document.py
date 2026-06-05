import os
from datetime import date

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "docs")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "Learning_Behavior_Analysis_Project_Documentation.docx")

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(90, 96, 112)
BLACK = RGBColor(0, 0, 0)
LIGHT_GRAY = "F2F4F7"
BORDER = "D9E2EC"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_borders(cell, color=BORDER):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = "w:{}".format(edge)
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=80, bottom=80, start=120, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for name, value in (("top", top), ("bottom", bottom), ("start", start), ("end", end)):
        element = margins.find(qn("w:" + name))
        if element is None:
            element = OxmlElement("w:" + name)
            margins.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def style_run(run, size=11, color=BLACK, bold=False, italic=False):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.bold = bold
    run.italic = italic


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.right_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for style_name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def add_header_footer(doc):
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.text = "Learning Behavior Analysis | Project Documentation"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    style_run(header.runs[0], size=9, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.text = "Prepared for academic project submission"
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    style_run(footer.runs[0], size=9, color=MUTED)


def add_masthead(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("PROJECT DOCUMENTATION")
    style_run(run, size=12, color=MUTED, bold=True)

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(6)
    run = title.add_run("Learning Behavior Analysis Using Data Mining Techniques")
    style_run(run, size=24, color=BLACK, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    run = subtitle.add_run(
        "A Flask-based student performance analysis system using Random Forest classification, dataset upload, analytics, and student record management."
    )
    style_run(run, size=12, color=MUTED)

    metadata = [
        ("Repository", "NSai01/Learning_behaviour_analysis_using_datamining_techs"),
        ("Application Type", "Python Flask web application"),
        ("Prepared Date", date.today().strftime("%B %d, %Y")),
        ("Status", "Updated with dataset upload and student records fixes"),
    ]
    for label, value in metadata:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        label_run = p.add_run(label + ": ")
        style_run(label_run, bold=True)
        value_run = p.add_run(value)
        style_run(value_run)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    for index, width in enumerate(widths):
        table.columns[index].width = Inches(width)

    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        cell = header_cells[index]
        cell.width = Inches(widths[index])
        set_cell_shading(cell, LIGHT_GRAY)
        set_cell_borders(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(header)
        style_run(run, bold=True)

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cell = cells[index]
            cell.width = Inches(widths[index])
            set_cell_borders(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(value)
            style_run(run)

    doc.add_paragraph()
    return table


def build_document():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    doc = Document()
    configure_document(doc)
    add_header_footer(doc)
    add_masthead(doc)

    doc.add_heading("1. Project Overview", level=1)
    doc.add_paragraph(
        "The Learning Behavior Analysis project is a web application that helps analyze student performance patterns from CSV datasets. It provides registration and login, a performance dashboard, prediction, analytics, data mining technique summaries, dataset upload with retraining, and a student records screen."
    )
    add_bullets(
        doc,
        [
            "Primary goal: classify student performance as Excellent, Average, or Poor.",
            "Target users: students, faculty, and academic project evaluators.",
            "Core dataset fields: gender, math score, reading score, and writing score.",
            "Prediction method: Random Forest classifier trained from the active dataset.",
        ],
    )

    doc.add_heading("2. Technology Stack", level=1)
    add_table(
        doc,
        ["Layer", "Technology", "Purpose"],
        [
            ("Backend", "Python Flask", "Routes, sessions, templates, upload handling, and prediction flow."),
            ("Database", "SQLite", "Stores registered students and latest prediction results."),
            ("Machine Learning", "scikit-learn RandomForestClassifier", "Classifies performance groups from student features."),
            ("Data Handling", "pandas, joblib", "CSV loading, cleaning, model training, and model persistence."),
            ("Frontend", "HTML, Bootstrap, Font Awesome, Chart.js, CSS", "Responsive dashboard, forms, tables, icons, and charts."),
        ],
        [1.25, 2.05, 3.2],
    )

    doc.add_heading("3. System Modules", level=1)
    add_table(
        doc,
        ["Module", "Route/File", "Description"],
        [
            ("Authentication", "/register, /login, /logout", "Allows user registration, password hashing, login, and session control."),
            ("Dashboard", "/dashboard", "Shows total students, performance groups, and average subject scores."),
            ("Prediction", "/prediction", "Accepts gender, reading score, and writing score, then predicts performance."),
            ("Analytics", "/analytics", "Displays group distribution and average score charts."),
            ("Data Mining", "/data-mining", "Explains included classification, clustering, pattern analysis, and storage methods."),
            ("Dataset Upload", "/upload-dataset", "Validates CSV files, replaces the active dataset, and retrains the model."),
            ("Student Records", "/students", "Lists registered users and their latest saved predictions."),
        ],
        [1.35, 1.65, 3.0],
    )

    doc.add_heading("4. Data Mining Techniques", level=1)
    doc.add_heading("Classification", level=2)
    doc.add_paragraph(
        "The application uses a Random Forest classifier to predict the performance category. The model uses gender, reading score, and writing score as inputs. Math score is used to derive the target class during training."
    )
    doc.add_heading("Clustering", level=2)
    doc.add_paragraph(
        "The clustering script applies K-Means to math and reading scores and saves a cluster chart. This supports grouping students with similar score behavior for pattern review."
    )
    doc.add_heading("Pattern Analysis", level=2)
    doc.add_paragraph(
        "The dashboard and analytics screens summarize group counts and score averages. These views help identify high-performing, moderate, and weak groups from the active dataset."
    )

    doc.add_heading("5. Dataset Upload Workflow", level=1)
    add_numbered(
        doc,
        [
            "The user opens Upload Dataset and selects a CSV file.",
            "The system checks that the file is a CSV and contains gender, math score, reading score, and writing score.",
            "Numeric score columns are converted safely and invalid rows are removed.",
            "Gender values are normalized from male/female or 1/0 into model-ready numeric values.",
            "The Random Forest model is retrained and saved with Python 3.7-compatible protocol.",
            "The cleaned dataset becomes the active dataset for dashboard and analytics pages.",
        ],
    )

    doc.add_heading("6. Recent Fixes Included", level=1)
    add_table(
        doc,
        ["Issue", "Fix Applied", "Benefit"],
        [
            ("Model loading error", "Added safe model loading and retraining fallback; saved model with protocol 4.", "Prevents startup failure on Python 3.7."),
            ("Dataset upload instability", "Saved the validated clean dataset after upload.", "Prevents dashboard errors from invalid uploaded rows."),
            ("Old database schema", "Added migration for missing prediction column.", "Student records work with older SQLite databases."),
            ("SQLite synced-folder errors", "Moved default runtime database to the system temp runtime folder with override support.", "Avoids disk I/O crashes in OneDrive-backed folders."),
            ("Blank student names", "Made the Students template use a safe display name and avatar initial.", "Prevents template errors on incomplete records."),
        ],
        [1.55, 2.75, 2.2],
    )

    doc.add_heading("7. Database Design", level=1)
    add_table(
        doc,
        ["Column", "Type", "Purpose"],
        [
            ("id", "INTEGER PRIMARY KEY", "Unique student account identifier."),
            ("name", "TEXT", "Registered student name."),
            ("email", "TEXT UNIQUE", "Login identity and unique account key."),
            ("password", "TEXT", "Hashed password generated by Werkzeug."),
            ("prediction", "TEXT", "Latest predicted performance group for the student."),
        ],
        [1.35, 1.65, 3.0],
    )

    doc.add_heading("8. Testing and Verification", level=1)
    add_bullets(
        doc,
        [
            "Verified authenticated GET requests for upload dataset, students, dashboard, analytics, data mining, and prediction pages.",
            "Verified POST upload with a valid CSV and confirmed dashboard, analytics, and prediction pages still render after retraining.",
            "Ran the standalone training script and confirmed model training accuracy output.",
            "Generated this project documentation as a DOCX artifact and render-checked it.",
        ],
    )

    doc.add_heading("9. How to Run the Project", level=1)
    add_numbered(
        doc,
        [
            "Open a terminal in the backend directory.",
            "Install required packages if needed: Flask, pandas, scikit-learn, joblib, matplotlib, and Werkzeug.",
            "Run python train_model.py if model.pkl needs to be regenerated.",
            "Run python app.py to start the Flask application.",
            "Open the local Flask URL in a browser and register or log in.",
        ],
    )

    doc.add_heading("10. Future Scope", level=1)
    add_bullets(
        doc,
        [
            "Add role-based admin access for dataset upload and student record review.",
            "Add export options for analytics reports.",
            "Show confusion matrix and model metrics after retraining.",
            "Store upload history and dataset version metadata.",
            "Add richer student behavior features such as attendance, study time, and assignment completion.",
        ],
    )

    doc.save(OUTPUT_PATH)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    build_document()
