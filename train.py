"""train.py - Step 2: train the LBPH face recognizer on the saved dataset."""
import os

import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_PATH = os.path.join(BASE_DIR, "trainer.yml")


def load_dataset():
    faces, labels = [], []
    if not os.path.isdir(DATASET_DIR):
        return faces, labels
    for folder in sorted(os.listdir(DATASET_DIR)):
        folder_path = os.path.join(DATASET_DIR, folder)
        if not (os.path.isdir(folder_path) and folder.isdigit()):
            continue
        student_id = int(folder)  # folder name == student id in the database
        for file in os.listdir(folder_path):
            img = cv2.imread(os.path.join(folder_path, file), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            faces.append(img)
            labels.append(student_id)
    return faces, labels


def main():
    faces, labels = load_dataset()
    if not faces:
        print("No face images found. Run register_face.py first.")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(labels))
    recognizer.write(MODEL_PATH)
    print(f"Trained on {len(faces)} images of {len(set(labels))} student(s).")
    print(f"Model saved to {MODEL_PATH}")
    print("Now run:  python recognize.py")


if __name__ == "__main__":
    main()
