# -*- coding: utf-8 -*-
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

# CSV dosyasını oku
df = pd.read_csv("pose_data.csv")

# Eksik veri varsa at
df = df.dropna()

# Özellikleri (X) ve etiketleri (y) ayır
X = df.drop("label", axis=1)
y = df["label"]

# Eğitim-test böl (80-20)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model oluştur ve eğit
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Test doğruluğu
y_pred = model.predict(X_test)
print("🔍 Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Modeli kaydet
joblib.dump(model, "posture_model.pkl")
print("✅ Model kaydedildi: posture_model.pkl")
