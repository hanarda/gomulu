import paho.mqtt.client as mqtt
import cv2
import numpy as np

def on_connect(client, userdata, flags, rc, *args):
    print("MQTT Sunucusuna bağlandı (Durum kodu: " + str(rc) + ")")
    if rc == 0:
        print("Bağlantı başarılı. Topic'e abone olunuyor...")
        client.subscribe("esp32/cam")
    else:
        print("Bağlantı başarısız! Hata kodu:", rc)

def on_subscribe(client, userdata, mid, granted_qos, *args):
    print("Abonelik başarılı. QoS:", granted_qos)

def on_message(client, userdata, msg):
    print(f"[DEBUG] Mesaj alındı. Topic: {msg.topic}, Payload uzunluğu: {len(msg.payload)}")

    try:
        # Gelen veriyi bir dosyaya kaydet (hata ayıklama için)
        with open("received_image.jpg", "wb") as f:
            f.write(msg.payload)

        # Veriyi numpy array'e çevir
        img_array = np.frombuffer(msg.payload, dtype=np.uint8)
        # Görüntüyü decode et
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if img is None:
            print("⚠️ Görüntü decode edilemedi!")
        else:
            print("✅ Görüntü boyutu:", img.shape)
            cv2.imshow("ESP32-CAM", img)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                print("ESC tuşuna basıldı. Çıkılıyor...")
                client.disconnect()
                cv2.destroyAllWindows()
    except Exception as e:
        print("❌ HATA:", str(e))

# MQTT istemcisini başlat (yeni API ile)
client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)

# Callback'leri bağla
client.on_connect = on_connect
client.on_subscribe = on_subscribe
client.on_message = on_message

# MQTT sunucusuna bağlan
client.connect("192.168.128.232", 1884, 60)

print("MQTT istemcisi çalışıyor ve sunucuya bağlanmaya çalışıyor...")
client.loop_forever()