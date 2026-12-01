# Smart Attendance System (Face Recognition)

A face-recognition attendance system built with **Python, OpenCV (LBPH), SQLite and Flask**.
Students are registered with their face, the camera recognises them, and attendance is
stored automatically. A web dashboard shows reports and exports CSV.

## Project structure

```
smart_attendance/
├── database.py        # SQLite tables + helper functions
├── register_face.py   # Step 1: add student + capture face images
├── train.py           # Step 2: train the face recognizer
├── recognize.py       # Step 3: live camera, marks attendance
├── app.py             # Step 4: Flask web dashboard
├── requirements.txt
└── templates/         # base.html, index.html, students.html, report.html
```

Folders created at run time: `dataset/` (face images), `trainer.yml` (trained model),
`attendance.db` (database).

## Requirements

- Python 3.8+
- A working webcam
- Good, even lighting when capturing and recognising faces

## Setup (one time)

```bash
cd smart_attendance
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

> Install **opencv-contrib-python** (not plain `opencv-python`). The face recognizer
> (`cv2.face`) lives only in the contrib package.

## Step-by-step execution

### Step 1 - Register a student
```bash
python register_face.py
```
Enter roll number, name and course. The webcam opens and captures 40 face images
(move your head slightly, change expression a little). Press `q` to stop early.
Repeat for every student.

### Step 2 - Train the model
```bash
python train.py
```
Run this **every time you register a new student**. It creates `trainer.yml`.

### Step 3 - Take attendance
```bash
python recognize.py
```
The camera opens. Known faces get a green box with name; unknown faces get a red box.
The first time a student is recognised today, the terminal prints "marked present".
Press `q` to stop.

### Step 4 - View reports
```bash
python app.py
```
Open http://127.0.0.1:5000 in a browser.

- `/` Dashboard: total / present / absent today
- `/students` All registered students and days present
- `/report` Pick a date, view the list, download CSV

## How it works

1. **Face detection** - a Haar Cascade classifier finds the face rectangle in each frame.
2. **Preprocessing** - the face is cropped, converted to grayscale and resized to 200x200.
3. **Training** - LBPH (Local Binary Patterns Histograms) turns each face into a histogram of
   local texture patterns. The label for each image is the student's database ID.
4. **Recognition** - for a new face, LBPH returns the closest ID and a *confidence distance*
   (lower = better match). If it is below `CONFIDENCE_THRESHOLD` (60) the match is accepted.
5. **Attendance** - the ID is looked up in the database and a row is inserted. A
   `UNIQUE(student_id, date)` constraint guarantees one entry per student per day.

## Database

| Table      | Columns                                      |
|------------|----------------------------------------------|
| students   | id, roll_no (unique), name, course, created_at |
| attendance | id, student_id (FK), date, time              |

## Troubleshooting

| Problem | Fix |
|---|---|
| `module 'cv2' has no attribute 'face'` | `pip uninstall opencv-python` then `pip install opencv-contrib-python` |
| Webcam does not open | Close other apps using the camera; try `cv2.VideoCapture(1)` |
| Everyone shows "Unknown" | Capture more samples in good light; raise `CONFIDENCE_THRESHOLD` to 70 |
| Wrong person recognised | Lower `CONFIDENCE_THRESHOLD` to 50 and re-register with more samples |
| New student not recognised | You forgot to run `python train.py` again |

## Ideas to extend (for extra marks)

- Admin login page for the dashboard
- Email / SMS to absent students
- Monthly attendance percentage chart
- Switch to `face_recognition` (deep-learning) for higher accuracy
- Liveness check (blink detection) to stop photo spoofing
