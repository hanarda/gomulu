import cv2
import numpy as np
import paho.mqtt.client as mqtt
import joblib
import os
import pandas as pd
import mediapipe as mp

class FocusStudyAssistant:
    def __init__(self):
        print("Sistem başlatılıyor...")

        # MediaPipe Pose setup
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()
        self.mp_drawing = mp.solutions.drawing_utils

        # Posture model
        print("Duruş modeli yükleniyor...")
        self.posture_model = joblib.load("data-train/posture_model.pkl")

        print("Sistem başlatıldı!")

    def process_frame(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pose_results = self.pose.process(rgb_frame)

        if pose_results.pose_landmarks:
            self.mp_drawing.draw_landmarks(frame, pose_results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)

            try:
                landmarks = pose_results.pose_landmarks.landmark
                pose_row = [val for lm in landmarks for val in (lm.x, lm.y)]
                X_input = pd.DataFrame([pose_row])
                prediction = self.posture_model.predict(X_input)[0]
                probability = self.posture_model.predict_proba(X_input)[0][prediction]

                label_text = "İyi Duruş" if prediction == 1 else "Kötü Duruş"
                color = (0, 255, 0) if prediction == 1 else (0, 0, 255)
                text = f"{label_text} ({probability:.2f})"
                cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

            except Exception as e:
                print("Duruş tahmini hatası:", e)

        return frame

# MQTT callback fonksiyonları
assistant = FocusStudyAssistant()

def on_connect(client, userdata, flags, rc, *args):
    print("MQTT Sunucusuna bağlandı (Durum kodu: " + str(rc) + ")")
    if rc == 0:
        client.subscribe("esp32/cam")
    else:
        print("Bağlantı başarısız! Hata kodu:", rc)

def on_message(client, userdata, msg):
    print(f"[DEBUG] Mesaj alındı. Topic: {msg.topic}, Payload uzunluğu: {len(msg.payload)}")
    try:
        img_array = np.frombuffer(msg.payload, dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if img is None:
            print("⚠️ Görüntü decode edilemedi!")
        else:
            print("✅ Görüntü alındı. Boyut:", img.shape)
            img = cv2.resize(img, (640, 480))
            img = assistant.process_frame(img)
            cv2.imshow("ESP32-CAM Asistan", img)

            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                print("ESC tuşuna basıldı. Çıkılıyor...")
                client.disconnect()
                cv2.destroyAllWindows()
    except Exception as e:
        print("❌ HATA:", str(e))

# MQTT başlat
client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect("192.168.128.232", 1884, 60)
print("MQTT istemcisi çalışıyor...")
client.loop_forever()
