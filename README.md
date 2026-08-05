<div align="center">

# ArtIdentifier Fullstack

### Sanat eseri görsellerinden sanatçı ve sanat akımı tahmini yapan Flutter + FastAPI prototipi

Türkçe · [English](README.en.md)

![Flutter](https://img.shields.io/badge/Flutter-Mobile-02569B?logo=flutter&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-EfficientNetB3-FF6F00?logo=tensorflow&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)

</div>

---

## Proje Özeti

ArtIdentifier Fullstack, kullanıcının kamera veya galeriden seçtiği bir sanat eseri görselini FastAPI servisine göndererek sanatçı ve sanat akımı tahmini yapmayı amaçlayan uçtan uca bir mobil uygulama prototipidir.

Proje üç bölümden oluşur:

- **TensorFlow modeli:** EfficientNetB3 tabanlı çok görevli sınıflandırma
- **FastAPI backend:** Görüntü kabul eden `/predict` endpoint'i
- **Flutter frontend:** Kamera, galeri, analiz ve sonuç ekranları

---

## Uygulama Görünümü

| Ana ekran | Seçilen eser | Analiz durumu |
|---|---|---|
| ![](docs/assets/artidentifier/home-screen.png) | ![](docs/assets/artidentifier/selected-artwork.png) | ![](docs/assets/artidentifier/analysis-loading.png) |

---

## Teknik Yapı

```mermaid
flowchart LR
    A[Flutter Mobil Uygulama] --> B[FastAPI /predict]
    B --> C[EfficientNetB3 Modeli]
    C --> D[Sanatçı Tahmini]
    C --> E[Sanat Akımı Tahmini]
    B --> F[artists.csv Metadata]
    F --> G[Biyografi ve Sanatçı Bilgisi]
```

---

## Kullanılan Teknolojiler

- Flutter
- Dart
- Python
- FastAPI
- TensorFlow / Keras
- EfficientNetB3
- Pandas
- scikit-learn
- Pillow

---

## Çalıştırma

### Flutter uygulaması

```bash
cd frontend
flutter pub get
flutter run
```

Android emülatöründe backend adresi:

```text
http://10.0.2.2:8000/predict
```

### Backend

```bash
cd backend
python -m uvicorn app:app --reload
```

Backend'in çalışması için şu dosyaların `backend` klasöründe bulunması gerekir:

```text
art_identifier_model.keras
artist_encoder.pkl
genre_columns.pkl
artists.csv
```

---

## Model Notu

Eğitilmiş `art_identifier_model.keras` dosyası büyük boyutu nedeniyle repository'ye eklenmemiştir.

Repository içinde veri hazırlama kodları, EfficientNetB3 eğitim scripti, FastAPI servisi ve Flutter mobil arayüzü bulunmaktadır.

Model yeniden üretilecekse veri seti hazırlanmalı ve sırasıyla şu scriptler çalıştırılmalıdır:

```bash
python analysis.py
python dataPreparation.py
python train_model.py
```

---

## Sınırlılıklar

- Eğitilmiş model ağırlıkları repository'de bulunmaz.
- Model olmadan Flutter arayüzü açılır ancak gerçek tahmin sonucu üretilemez.
- Proje üretim sistemi değil, eğitim ve portföy amaçlı bir prototiptir.
- Tahmin kalitesi kullanılan veri setine ve yeniden eğitim sürecine bağlıdır.

---

## Amaç

Bu proje, bir görüntü sınıflandırma modelinin mobil uygulama ve API ile nasıl birleştirilebileceğini gösteren sade bir uçtan uca yapay zekâ prototipidir.
