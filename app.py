
import streamlit as st
import sqlite3
import re
import cv2
import numpy as np
import pytesseract
import tempfile
import os

from pathlib import Path
from PIL import Image, ImageOps
from deepface import DeepFace

# -------------------------------
# 1. PROJECT CONFIGURATION
# -------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "authentication.db"

TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if TESSERACT_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)

st.set_page_config(
    page_title="AI User Authentication",
    page_icon="🔐",
    layout="centered"
)

# -------------------------------
# 2. DATABASE CONNECTION
# -------------------------------

def get_users():

    with sqlite3.connect(DB_PATH) as conn:

        users = conn.execute(
            """
            SELECT user_id, full_name, dob, face_image_path
            FROM users
            """
        ).fetchall()

    return users


# -------------------------------
# 3. FACE RECOGNITION
# -------------------------------

def recognize_face(captured_image):

    users = get_users()

    if not users:
        return None

    with tempfile.NamedTemporaryFile(
        suffix=".jpg", delete=False
    ) as temp:

        temp.write(captured_image)
        captured_path = temp.name

    try:

        for user_id, name, dob, face_path in users:

            if not Path(face_path).exists():
                continue

            try:

                result = DeepFace.verify(
                    img1_path=captured_path,
                    img2_path=face_path,
                    model_name="Facenet",
                    detector_backend="opencv",
                    enforce_detection=True
                )

                if result["verified"]:

                    return {
                        "user_id": user_id,
                        "name": name,
                        "distance": result["distance"]
                    }

            except Exception as error:

                st.warning(
                    f"Could not compare with {name}: {error}"
                )

        return None

    finally:

        if os.path.exists(captured_path):
            os.remove(captured_path)


# -------------------------------
# 4. IMAGE PREPROCESSING
# -------------------------------

def preprocess_image(image):

    image = ImageOps.exif_transpose(image).convert("RGB")

    img_array = np.array(image)

    gray = cv2.cvtColor(
        img_array,
        cv2.COLOR_RGB2GRAY
    )

    resized = cv2.resize(
        gray,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    processed = cv2.threshold(
        resized,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    return processed


# -------------------------------
# 5. OCR TEXT EXTRACTION
# -------------------------------

def extract_details(image_bytes):

    from io import BytesIO

    image = Image.open(
        BytesIO(image_bytes)
    )

    processed = preprocess_image(image)

    extracted_text = pytesseract.image_to_string(
        processed,
        config="--oem 3 --psm 6"
    )

    return extracted_text


# -------------------------------
# 6. NAME AND DOB EXTRACTION
# -------------------------------

def normalize_date(value):

    from datetime import datetime

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d.%m.%Y"
    ]

    for fmt in formats:

        try:

            return datetime.strptime(
                value.strip(), fmt
            ).strftime("%Y-%m-%d")

        except ValueError:
            pass

    return None


def parse_details(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    name = None
    dob = None

    for i, line in enumerate(lines):

        match = re.search(
            r"\bname\s*[:\-]?\s*(.*)$",
            line,
            re.IGNORECASE
        )

        if match:

            candidate = match.group(1).strip(" :-")

            if candidate:
                name = candidate

            elif i + 1 < len(lines):
                name = lines[i + 1]

            break

    date_pattern = (
        r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4}"
        r"|\d{4}-\d{2}-\d{2}"
        r"|\d{1,2}\.\d{1,2}\.\d{4})\b"
    )

    for line in lines:

        if re.search(
            r"\b(dob|date of birth|birth)\b",
            line,
            re.IGNORECASE
        ):

            match = re.search(date_pattern, line)

            if match:
                dob = normalize_date(match.group(1))
                break

    return {
        "name": name,
        "dob": dob
    }


# -------------------------------
# 7. IDENTITY VERIFICATION
# -------------------------------

def verify_identity(details, expected_user_id):

    if not details["name"] or not details["dob"]:
        return False

    def normalize_name(value):

        return re.sub(
            r"\s+", " ", value.strip()
        ).casefold()

    with sqlite3.connect(DB_PATH) as conn:

        user = conn.execute(
            """
            SELECT full_name, dob
            FROM users
            WHERE user_id = ?
            """,
            (expected_user_id,)
        ).fetchone()

    if user is None:
        return False

    registered_name, registered_dob = user

    name_match = (
        normalize_name(details["name"])
        == normalize_name(registered_name)
    )

    dob_match = details["dob"] == registered_dob

    return name_match and dob_match


# -------------------------------
# 8. STREAMLIT FRONTEND
# -------------------------------

st.title("🔐 AI-Based User Authentication")

st.write(
    "Face Recognition and Identity Card Verification"
)

st.info(
    "This is an academic demonstration. "
    "Use consenting participants and dummy identity cards."
)

st.divider()

st.subheader("Stage 1: Face Recognition")

st.write(
    "Capture your face using the camera."
)

face_image = st.camera_input(
    "Capture your face"
)

st.divider()

st.subheader("Stage 2: Identity Card Verification")

st.write(
    "Upload your sample identity card."
)

id_image = st.file_uploader(
    "Upload ID card",
    type=["jpg", "jpeg", "png"]
)

st.divider()

# -------------------------------
# 9. AUTHENTICATION BUTTON
# -------------------------------

if st.button(
    "Verify Identity",
    type="primary",
    use_container_width=True
):

    if face_image is None or id_image is None:

        st.warning(
            "Please capture your face and upload an ID card."
        )

    else:

        with st.spinner(
            "Verifying your identity..."
        ):

            try:

                # Stage 1: Face matching

                st.write("### Face Recognition")

                face_result = recognize_face(
                    face_image.getvalue()
                )

                if face_result is None:

                    st.error(
                        "Face not recognized. Access denied."
                    )

                else:

                    st.success(
                        "Face matched: "
                        + face_result["name"]
                    )

                    # Stage 2: OCR

                    st.write("### Identity Card OCR")

                    extracted_text = extract_details(
                        id_image.getvalue()
                    )

                    details = parse_details(
                        extracted_text
                    )

                    st.write("Extracted OCR text:")
                    st.code(extracted_text)

                    st.write("Extracted Name:", details["name"])
                    st.write("Extracted DOB:", details["dob"])

                    # Compare with database

                    identity_match = verify_identity(
                        details,
                        face_result["user_id"]
                    )

                    # Final result

                    if identity_match:

                        st.success(
                            "ACCESS GRANTED"
                        )

                        st.balloons()

                        st.write(
                            "Welcome, "
                            + face_result["name"]
                        )

                    else:

                        st.error(
                            "ACCESS DENIED"
                        )

                        st.warning(
                            "Identity card details "
                            "do not match the database."
                        )

            except Exception as error:

                st.error(
                    f"Verification error: {error}"
                )

st.divider()

st.caption(
    "AI User Authentication | Deep Learning Project"
)
