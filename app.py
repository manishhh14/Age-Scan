import os
import io
import datetime
import numpy as np
from flask import Flask, render_template, request, send_file, send_from_directory
from werkzeug.utils import secure_filename
import tensorflow as tf
from PIL import Image as PILImage
import matplotlib.pyplot as plt
import qrcode

# ReportLab imports
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image as RLImage,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm

# -------------------------------------------------------
# CONFIG
# -------------------------------------------------------
MODEL_PATH = "bone_age_model.keras"
UPLOAD_FOLDER = "uploads"
REPORTS_FOLDER = "reports"
ALLOWED_EXT = {"png", "jpg", "jpeg", "jfif"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["REPORTS_FOLDER"] = REPORTS_FOLDER

# -------------------------------------------------------
# LOAD MODEL
# -------------------------------------------------------
print("Loading model...")
model = tf.keras.models.load_model(MODEL_PATH, compile=False)
print("Model loaded successfully!")

# -------------------------------------------------------
# MEDICAL EXPLANATIONS
# -------------------------------------------------------
MEDICAL_EXPLANATIONS = {
    "Normal": {
        "summary": "Bone age is within expected range for the chronological age.",
        "diagnosis": [
            "No abnormalities suggested by bone age.",
            "Routine growth monitoring is sufficient."
        ],
        "recommendations": [
            "Balanced nutrition and regular pediatric visits.",
            "Follow scheduled growth assessments."
        ],
    },
    "Premature": {
        "summary": "Bone age is lower than expected — delayed skeletal maturation.",
        "diagnosis": [
            "Possible growth hormone deficiency.",
            "Possible nutritional deficiencies.",
            "Chronic illness or genetic causes may be involved."
        ],
        "recommendations": [
            "Refer for pediatric endocrine evaluation.",
            "Assess nutritional status.",
            "Clinical correlation required."
        ],
    },
    "Delayed/Post-mature": {
        "summary": "Bone age is higher than expected — advanced skeletal maturation.",
        "diagnosis": [
            "Possible precocious puberty.",
            "Possible excess sex hormones.",
            "Endocrine dysfunction or genetic syndromes."
        ],
        "recommendations": [
            "Evaluate for hormonal imbalance.",
            "Refer to endocrinologist if needed.",
            "Clinical correlation essential."
        ],
    }
}

# -------------------------------------------------------
# HELPERS
# -------------------------------------------------------
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def preprocess_image(path):
    img = PILImage.open(path).convert("RGB")
    img = img.resize((224, 224))
    arr = np.array(img) / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr

def classify_maturity(pred_age_months, actual_age_months):
    """
    Normal range = ± max(12 months, 10% of chronological age)
    """
    threshold = max(12, actual_age_months * 0.10)
    low = actual_age_months - threshold
    high = actual_age_months + threshold

    if pred_age_months < low:
        return "Premature", (low, high)
    elif pred_age_months > high:
        return "Delayed/Post-mature", (low, high)
    else:
        return "Normal", (low, high)

def make_chart(pred_age, actual_age, normal_range):
    low, high = normal_range
    labels = ["Chronological", "Predicted"]
    values = [actual_age, pred_age]

    fig, ax = plt.subplots(figsize=(4, 2.4))
    bars = ax.bar(labels, values, color=["gray", "#2b7cff"], edgecolor="black")

    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_ylim(0, max(values + [high]) * 1.3)
    ax.set_ylabel("Age (months)")
    ax.set_title("Bone Age vs Chronological Age")

    # Normal band
    ax.axhspan(low, high, alpha=0.18, color="green")

    for i, v in enumerate(values):
        ax.text(i, v + 3, str(round(v, 2)), ha="center", fontsize=9)

    buf = io.BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format="PNG", dpi=120)
    plt.close(fig)
    buf.seek(0)
    return buf

def make_qr(pred_age, maturity_status, patient_info):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    text = f"Bone Age: {pred_age} | Status: {maturity_status} | Date: {now}"
    if patient_info:
        for k, v in patient_info.items():
            text += f" | {k}: {v}"

    qr = qrcode.QRCode(box_size=3, border=2)
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def scale_rl_image(source, width_mm):
    """Scale PIL/BytesIO/path image to fixed width."""
    if isinstance(source, (str, os.PathLike)):
        img = PILImage.open(source)
    else:
        source.seek(0)
        img = PILImage.open(source)

    w, h = img.size
    aspect = h / w

    width_pt = width_mm * mm
    height_pt = width_pt * aspect

    if isinstance(source, (str, os.PathLike)):
        return RLImage(source, width=width_pt, height=height_pt)

    source.seek(0)
    return RLImage(source, width=width_pt, height=height_pt)

# -------------------------------------------------------
# PDF GENERATION (SAFE, NON-OVERFLOW)
# -------------------------------------------------------
def generate_pdf(pred_age, maturity_class, image_path, actual_age, patient_info):
    _, normal_range = classify_maturity(pred_age, actual_age)

    chart = make_chart(pred_age, actual_age, normal_range)
    qr = make_qr(pred_age, maturity_class, patient_info)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = os.path.join(REPORTS_FOLDER, f"bone_report_{ts}.pdf")

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()
    title = ParagraphStyle("title", parent=styles["Heading1"], alignment=1)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"])
    normal = styles["Normal"]

    story = []

    # Header
    story.append(Paragraph("GLOBAL CHILDREN'S HOSPITAL", title))
    story.append(Paragraph("Bone Age Assessment Report", h2))
    story.append(Spacer(1, 12))

    # Patient Info
    story.append(Paragraph("<b>Patient Details</b>", h2))
    for k, v in patient_info.items():
        story.append(Paragraph(f"<b>{k}:</b> {v}", normal))
    story.append(Paragraph(f"<b>Age (months):</b> {int(actual_age)}", normal))
    story.append(Spacer(1, 12))

    # TWO COLUMN LAYOUT (SAFE)
    table = Table(
        [
            [
                Paragraph(f"<b>Chronological Age:</b> {actual_age} months<br/>"
                          f"<b>Predicted Bone Age:</b> {pred_age} months<br/>"
                          f"<b>Status:</b> {maturity_class}", normal),
                scale_rl_image(image_path, 70)
            ]
        ],
        colWidths=[doc.width * 0.55, doc.width * 0.45]
    )
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 14))

    # Chart
    story.append(scale_rl_image(chart, 120))
    story.append(Spacer(1, 14))

    # Clinical Explanation
    expl = MEDICAL_EXPLANATIONS[
        "Premature" if "Premature" in maturity_class
        else "Delayed/Post-mature" if "Delayed" in maturity_class
        else "Normal"
    ]

    story.append(Paragraph("<b>Clinical Explanation</b>", h2))
    story.append(Paragraph(expl["summary"], normal))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Possible Diagnoses</b>", h2))
    for d in expl["diagnosis"]:
        story.append(Paragraph(f"• {d}", normal))

    story.append(Paragraph("<b>Recommendations</b>", h2))
    for r in expl["recommendations"]:
        story.append(Paragraph(f"• {r}", normal))

    story.append(Spacer(1, 16))

    # QR Code
    story.append(scale_rl_image(qr, 30))
    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "<i>Report generated automatically. Interpretation must be correlated clinically.</i>",
            ParagraphStyle("footer", parent=normal, fontSize=8, textColor=colors.grey)
        )
    )

    doc.build(story)

    return pdf_path

# -------------------------------------------------------
# ROUTES
# -------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/", methods=["POST"])
def process():
    file = request.files.get("file")
    if not file:
        return "No file uploaded", 400

    if not allowed_file(file.filename):
        return "Invalid file type", 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)

    # Patient data
    age_raw = request.form.get("patient_age", "")
    if age_raw.lower().endswith("m"):
        actual_age = float(age_raw[:-1])
    else:
        actual_age = float(age_raw) * 12

    patient_info = {
        "Name": request.form.get("patient_name", "N/A"),
        "Age Entered": request.form.get("patient_age", "N/A"),
        "Gender": request.form.get("patient_gender", "N/A"),
        "Doctor": request.form.get("patient_doctor", "N/A"),
        "Reference ID": request.form.get("patient_ref", "N/A"),
    }

    # Prediction
    arr = preprocess_image(save_path)
    pred = model.predict(arr)[0][0]
    pred_age = round(float(pred), 2)

    maturity_class, normal_range = classify_maturity(pred_age, actual_age)

    report = generate_pdf(pred_age, maturity_class, save_path, actual_age, patient_info)

    return render_template(
        "result.html",
        prediction=pred_age,
        maturity=maturity_class,
        pdf_filename=os.path.basename(report),
        uploaded_filename=filename,
        patient_info=patient_info,
        actual_age_months=int(actual_age),
        normal_low=int(normal_range[0]),
        normal_high=int(normal_range[1])
    )

@app.route("/uploads/<path:filename>")
def uploads(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/reports/<path:filename>")
def download_report(filename):
    return send_from_directory(REPORTS_FOLDER, filename, as_attachment=True)

@app.route("/download_last")
def download_last():
    files = sorted([f for f in os.listdir(REPORTS_FOLDER) if f.endswith(".pdf")])
    if not files:
        return "No reports found", 404
    return send_file(os.path.join(REPORTS_FOLDER, files[-1]), as_attachment=True)

# -------------------------------------------------------
# MAIN
# -------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000, use_reloader=True)
