# 🔐 AI User Authentication

A two-stage authentication system that combines **face recognition** and **ID card verification (OCR)**. A user is granted access only if their live face matches a registered user **and** the name and date of birth printed on their ID card match that same user's record in the database.

> **Academic demonstration.** Use only consenting participants and dummy/sample ID cards. Do not upload real personal documents or photos of real people.

---

## How it works

```
Camera capture ──► Face recognition (DeepFace + Facenet) ──► matched user
                                                                  │
ID card upload ──► Preprocessing ──► OCR (Tesseract) ──► Name + DOB parsing
                                                                  │
                                         Compare with database record
                                                                  │
                                              ACCESS GRANTED / DENIED
```

**Stage 1: Face recognition**
The user captures a photo with the webcam. The photo is compared against every registered face image using DeepFace (Facenet model, OpenCV detector). The first verified match identifies the user.

**Stage 2: ID card verification**
The uploaded ID card image is converted to grayscale, upscaled 2x, and thresholded (Otsu) to improve OCR accuracy. Tesseract extracts the text, regex rules pull out the **name** and **date of birth** (supports `DD/MM/YYYY`, `DD-MM-YYYY`, `YYYY-MM-DD`, `DD.MM.YYYY`), and both are checked against the database entry of the user identified in Stage 1.

Access is granted only when **both stages pass**.

---

## Tech stack

| Area | Tools |
|------|-------|
| Frontend | Streamlit |
| Face recognition | DeepFace (Facenet), OpenCV |
| OCR | Tesseract, pytesseract |
| Image processing | OpenCV, Pillow, NumPy |
| Database | SQLite |
| Language | Python 3.11 |

---

## Project structure

```
AI_User_Authentication/
├── app.py                        # Streamlit app (face + ID verification)
├── check_db.py                   # Prints all tables and rows of the database
├── AI_User_Authentication.ipynb  # Notebook for building and testing the pipeline
├── authentication.db             # SQLite database of registered users (local use)
├── registered_faces/             # Registered face images (local use)
├── uploaded_ids/                 # Uploaded ID cards (local use)
└── *.jpg                         # Sample dummy ID cards for testing
```

The `users` table used by the app has these columns: `user_id`, `full_name`, `dob`, `face_image_path`.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/anjanav6342/AI-User-Authentication.git
cd AI-User-Authentication
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
```

### 3. Install dependencies

```bash
python -m pip install streamlit deepface opencv-python pytesseract pillow numpy
```

### 4. Install Tesseract OCR

`pytesseract` only wraps the Tesseract program, so it must be installed separately.
On Windows, install it from the [UB Mannheim builds](https://github.com/UB-Mannheim/tesseract/wiki). `app.py` looks for it at:

```
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If you installed it elsewhere, update `TESSERACT_PATH` in `app.py`.

### 5. Prepare the database

The app expects `authentication.db` in the project folder with a `users` table containing `user_id`, `full_name`, `dob` (stored as `YYYY-MM-DD`) and `face_image_path` for each registered person. Use `check_db.py` to confirm what is stored:

```bash
python check_db.py
```

---

## Run the app

```bash
python -m streamlit run app.py
```

Then in the browser:

1. **Stage 1:** capture your face with the camera.
2. **Stage 2:** upload your (sample) ID card.
3. Click **Verify Identity**.

The app shows the face match result, the raw OCR text, the extracted name and DOB, and the final **ACCESS GRANTED / ACCESS DENIED** decision.

---

## Sample data

The `.jpg` files in this repository are **dummy ID card templates** for testing the OCR stage. Each registered face in the database should correspond to the person shown on the matching sample card.

---

## Limitations

- OCR accuracy depends on image quality, fonts and card layout. The name/DOB parser expects a `Name` label and a `DOB` / `Date of Birth` label on the card.
- Face matching compares the captured photo against every registered image one by one, so it slows down as the number of users grows.
- There is no liveness detection, so a printed photo could fool the face stage.
- This is a learning project, not a production security system.

## Future improvements

- Liveness detection (blink or head-turn check)
- Precomputed face embeddings stored in the database for faster matching
- Support for more ID layouts using a trained text detector
- User registration page inside the app

---

## Privacy note

Face images, ID uploads and user databases are personal data. Keep `registered_faces/`, `uploaded_ids/` and `*.db` out of public repositories unless they contain only dummy or consented sample data.

---

## Author

**Anjana V**
Data Science Intern, Luminar Technolab
GitHub: [@anjanav6342](https://github.com/anjanav6342)
