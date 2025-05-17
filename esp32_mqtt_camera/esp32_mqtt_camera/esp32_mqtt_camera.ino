#include <WiFi.h>
#include <PubSubClient.h>
#include "esp_camera.h"

// Wi-Fi Ayarları
const char* ssid = "Galaxy A5232F2";
const char* password = "ognu7019";

// MQTT Ayarları
const char* mqtt_server = "192.168.128.232";
const int mqtt_port = 1884;
const char* mqtt_topic = "esp32/cam";

WiFiClient espClient;
PubSubClient client(espClient);

// Kamera Pinleri (AI-Thinker ESP32-CAM için)
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

void setup_wifi() {
  WiFi.begin(ssid, password);
  Serial.print("WiFi'ye bağlanılıyor");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("WiFi Bağlı. IP: ");
  Serial.println(WiFi.localIP());
}

void setup_camera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_QVGA; // 320x240
  config.jpeg_quality = 10;
  config.fb_count = 1;

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Kamera başlatılamadı. Hata kodu: 0x%x", err);
    while (true);
  }
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("MQTT'ye bağlanılıyor...");
    String clientId = "ESP32-CAM-" + String(random(0, 9999)); // Düzeltildi
    if (client.connect(clientId.c_str())) {
      Serial.println("bağlandı");
    } else {
      Serial.print("bağlantı hatası, tekrar deneniyor (");
      Serial.print(client.state());
      Serial.println(")");
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  setup_wifi();
  setup_camera();
  client.setServer(mqtt_server, mqtt_port);
  client.setBufferSize(16384); // MQTT tampon boyutunu artır
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Kamera görüntüsü alınamadı");
    return;
  } else {
    Serial.printf("Görüntü boyutu: %u byte\n", fb->len);
  }

  // Görüntüyü MQTT ile gönder
  bool success = client.publish(mqtt_topic, fb->buf, fb->len, true);
  if (success) {
    Serial.println("Görüntü gönderildi");
  } else {
    Serial.println("Görüntü gönderimi başarısız");
  }

  esp_camera_fb_return(fb);
  delay(100); // 100ms = saniyede yaklaşık 10 kare
}