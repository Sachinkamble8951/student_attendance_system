"""register_face.py - Step 1: register a student and capture face samples."""
import os

import cv2

from database import add_student, init_db

SAMPLES = 40  # number of face images to capture per student
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")


def main():
    init_db()
    roll_no = input("Enter roll number : ").strip()
    name = input("Enter student name : ").strip()
    course = input("Enter course (e.g. BCA): ").strip()
    if not roll_no or not name:
        print("Roll number and name are required.")
        return

    student_id = add_student(roll_no, name, course)
    save_dir = os.path.join(DATASET_DIR, str(student_id))
    os.makedirs(save_dir, exist_ok=True)

    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("Could not open the webcam.")
        return

    print(f"Registered {name} with ID {student_id}. Look at the camera... (press 'q' to stop)")
    count = 0
    while count < SAMPLES:
        ok, frame = cam.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detector.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))

        for (x, y, w, h) in faces:
            count += 1
            face = cv2.resize(gray[y:y + h, x:x + w], (200, 200))
            cv2.imwrite(os.path.join(save_dir, f"{count}.jpg"), face)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f"Captured {count}/{SAMPLES}", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            if count >= SAMPLES:
                break

        cv2.imshow("Register Face", frame)
        if cv2.waitKey(100) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()
    print(f"Done. {count} samples saved in {save_dir}")
    print("Now run:  python train.py")


if __name__ == "__main__":
    main()
