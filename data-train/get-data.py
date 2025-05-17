import cv2
import mediapipe as mp
import csv
import os

# MediaPipe pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

# CSV dosyası
csv_path = "pose_data.csv"
file_exists = os.path.exists(csv_path)

# Başlıklar (vücut noktalarının x, y koordinatları)
headers = ["label"]
for i in range(33):
    headers += [f"x_{i}", f"y_{i}"]

# CSV aç ve başlık yaz (ilk çalıştırmada)
with open(csv_path, mode="a", newline="") as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(headers)

# Kamera başlat
cap = cv2.VideoCapture(0)

print("Veri toplamak için:\n - 'd' → Düzgün duruş\n - 'b' → Bozuk duruş\n - 'q' → Çıkış")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    if results.pose_landmarks:
        mp.solutions.drawing_utils.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    cv2.imshow("Veri Toplama", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key in [ord('d'), ord('b')]:
        label = 1 if key == ord('d') else 0
        if results.pose_landmarks:
            row = [label]
            for lm in results.pose_landmarks.landmark:
                row.append(lm.x)
                row.append(lm.y)
            with open(csv_path, mode="a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(row)
            print("✅ Veri kaydedildi:", "Düzgün" if label == 1 else "Bozuk")

cap.release()
cv2.destroyAllWindows()
