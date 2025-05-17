import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from ultralytics import YOLO
import torch

def train_yolo_model():
    # YOLO modelini yükle (YOLOv8n kullanıyoruz)
    model = YOLO('models/yolov8n.pt')
    
    # Cihaz kontrolü (GPU/CPU)
    device = '0' if torch.cuda.is_available() else 'cpu'
    
    # Eğitim parametreleri
    training_args = {
        'data': 'datasets/object-detection.yaml',  # YAML dosyasının doğru yolu
        'epochs': 100,                    # Eğitim epoch sayısı
        'imgsz': 640,                     # Görüntü boyutu
        'batch': 16,                      # Batch size
        'patience': 50,                   # Early stopping patience
        'device': device,                 # GPU/CPU
        'workers': 8,                     # Veri yükleme iş parçacığı sayısı
        'project': 'runs/train',          # Çıktı dizini
        'name': 'yolo_object_detection',  # Deneme adı
        'exist_ok': True,                 # Var olan dizini üzerine yaz
        'pretrained': True,               # Önceden eğitilmiş ağırlıkları kullan
        'optimizer': 'auto',              # Optimizer seçimi
        'verbose': True,                  # Detaylı çıktı
        'seed': 42,                       # Rastgele sayı üreteci için seed
        'deterministic': True             # Deterministik eğitim
    }
    
    # Modeli eğit
    try:
        results = model.train(**training_args)
    except Exception as e:
        print(f"Eğitim sırasında bir hata oluştu: {e}")
        return None
    
    # Eğitilmiş modeli kaydet
    model.save('models/yolo_object_detection.pt')
    
    return results

if __name__ == "__main__":
    print("YOLO modeli eğitimi başlıyor...")
    results = train_yolo_model()
    if results:
        print("Eğitim tamamlandı!")
    else:
        print("Eğitim başarısız oldu.")