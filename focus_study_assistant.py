import cv2
import mediapipe as mp
import pandas as pd
import joblib
import numpy as np
import json
import os
from ultralytics import YOLO

class FocusStudyAssistant:
    def __init__(self):
        print("Sistem başlatılıyor...")

        # Duruş tespiti için MediaPipe başlat
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Duruş modeli yükle
        print("Duruş modeli yükleniyor...")
        self.posture_model = joblib.load("data-train/posture_model.pkl")
        
        # Nesne tanıma modeli yükle (YOLO with PyTorch)
        print("Nesne tanıma modeli yükleniyor...")
        model_path = os.path.join("object_detection/models/yolo_object_detection.pt")
        if not os.path.exists(model_path):
            raise Exception("Nesne tanıma modeli bulunamadı! Önce modeli eğitmeniz gerekiyor.")
        self.object_model = YOLO(model_path)  
        
        # Sınıf etiketlerini yükle
        class_labels_path = os.path.join("models", "class_labels.json")
        if not os.path.exists(class_labels_path):
            raise Exception("Sınıf etiketleri bulunamadı!")
        with open(class_labels_path, 'r') as f:
            self.classes = json.load(f)
        
        self.img_size = (224, 224)  
        print("Sistem başlatıldı!")
    
    def detect_objects(self, frame):
        # Perform inference with YOLO model
        results = self.object_model.predict(source=frame, conf=0.25, verbose=False)
        
        # Annotate frame with YOLO results (plot returns RGB)
        annotated_frame = results[0].plot()
        
        # Convert back to BGR for OpenCV compatibility
        #annotated_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_RGB2BGR)
        
        detected_objects = []
        
        # Extract detected objects for display in process_frame
        for result in results:
            boxes = result.boxes  # Bounding boxes
            for box in boxes:
                confidence = box.conf.item()  
                class_id = int(box.cls.item())  
                label = self.classes.get(str(class_id), "Unknown")  
                detected_objects.append((label, confidence))
        
        return annotated_frame, detected_objects
    
    def process_frame(self, frame):
        # Duruş tespiti
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pose_results = self.pose.process(rgb_frame)
        
        posture_status = None
        
        if pose_results.pose_landmarks:
            # Duruş landmarkları çiz
            self.mp_drawing.draw_landmarks(
                frame, pose_results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
            
            # Duruş tahmini yap
            landmarks = pose_results.pose_landmarks.landmark
            pose_row = []
            for lm in landmarks:
                pose_row += [lm.x, lm.y]
                
            X_input = pd.DataFrame([pose_row])
            try:
                prediction = self.posture_model.predict(X_input)[0]
                probability = self.posture_model.predict_proba(X_input)[0][prediction]
                
                label_text = "İyi Duruş" if prediction == 1 else "Kötü Duruş"
                color = (0, 255, 0) if prediction == 1 else (0, 0, 255)
                
                text = f"{label_text} ({probability:.2f})"
                cv2.putText(frame, text, (50, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                
                posture_status = (label_text, probability)
            except Exception as e:
                print("Duruş tahmini hatası:", e)
        
        # Nesne tespiti
        frame, detected_objects = self.detect_objects(frame)
        
        # Durum bilgisini ekrana yaz
        # if detected_objects:
        #     y_pos = 90
        #     cv2.putText(frame, "Tespit Edilen Nesneler:", (50, y_pos),
        #                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        #     for obj, conf in detected_objects:
        #         y_pos += 30
        #         cv2.putText(frame, f"- {obj}", (70, y_pos),
        #         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        if not cap.isOpened():
            raise Exception("Kamera başlatılamadı!")
        
        print("\nDers Çalışma Asistanı başlatıldı!")
        print("Kontroller:")
        print("- 'q': Çıkış")
        print("- 'f': Tam ekran/normal ekran geçişi")
        
        is_fullscreen = False
        window_name = "Ders Çalışma Asistanı"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Kameradan görüntü alınamıyor...")
                    break
                    
                frame = cv2.flip(frame, 1)
                processed_frame = self.process_frame(frame)
                
                cv2.imshow(window_name, processed_frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('f'):
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, 
                                           cv2.WINDOW_FULLSCREEN)
                    else:
                        cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, 
                                           cv2.WINDOW_NORMAL)
        
        except KeyboardInterrupt:
            print("\nProgram kullanıcı tarafından sonlandırıldı.")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("\nProgram kapatıldı.")

if __name__ == "__main__":
    try:
        assistant = FocusStudyAssistant()
        assistant.run()
    except Exception as e:
        print(f"\nHata: {str(e)}")
        if "Nesne tanıma modeli bulunamadı" in str(e):
            print("\nÖnce şu adımları tamamlamalısınız:")
            print("1. python data_preparing.py  (veri toplamak için)")
            print("2. python object_model_train.py (modeli eğitmek için)")