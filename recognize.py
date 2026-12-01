"""recognize.py - Step 3: live face recognition that marks attendance automatically."""
import os

import cv2

from database import get_student, init_db, mark_attendance

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "trainer.yml")

# LBPH confidence: LOWER = better match. Below this value we accept the match.
CONFIDENCE_THRESHOLD = 60


def main():
    init_db()
    if not os.path.exists(MODEL_PATH):
        print("trainer.yml not found. Run train.py first.")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_PATH)
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("Could not open the webcam.")
        return

    already_seen = set()  # avoid hitting the database on every frame
    print("Attendance running... press 'q' to quit.")

    while True:
        ok, frame = cam.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detector.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))

        for (x, y, w, h) in faces:
            face = cv2.resize(gray[y:y + h, x:x + w], (200, 200))
            student_id, confidence = recognizer.predict(face)

            if confidence < CONFIDENCE_THRESHOLD:
                student = get_student(student_id)
                if student is None:
                    label, color = "Unknown", (0, 0, 255)
                else:
                    label, color = student["name"], (0, 255, 0)
                    if student_id not in already_seen:
                        newly_marked = mark_attendance(student_id)
                        already_seen.add(student_id)
                        status = "marked present" if newly_marked else "already marked today"
                        print(f"{student['name']} ({student['roll_no']}) - {status}")
                text = f"{label} ({round(100 - confidence)}%)"
            else:
                text, color = "Unknown", (0, 0, 255)

            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow("Smart Attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
