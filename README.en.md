<div align="center">

# ArtIdentifier Fullstack

### A Flutter and FastAPI prototype for artist and art-movement prediction from artwork images

[Türkçe](README.md) · English

![Flutter](https://img.shields.io/badge/Flutter-Mobile-02569B?logo=flutter&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-EfficientNetB3-FF6F00?logo=tensorflow&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)

</div>

---

## Overview

ArtIdentifier Fullstack is an end-to-end mobile prototype designed to send an artwork image selected from the camera or gallery to a FastAPI service and predict its artist and art movement.

The project contains three main components:

- **TensorFlow model:** EfficientNetB3-based multi-task classification
- **FastAPI backend:** Image prediction through the `/predict` endpoint
- **Flutter frontend:** Camera, gallery, analysis, and result flows

---

## Application Preview

| Home screen | Selected artwork | Analysis state |
|---|---|---|
| ![](docs/assets/artidentifier/home-screen.png) | ![](docs/assets/artidentifier/selected-artwork.png) | ![](docs/assets/artidentifier/analysis-loading.png) |

---

## Architecture

```mermaid
flowchart LR
    A[Flutter Mobile App] --> B[FastAPI /predict]
    B --> C[EfficientNetB3 Model]
    C --> D[Artist Prediction]
    C --> E[Art Movement Prediction]
    B --> F[artists.csv Metadata]
    F --> G[Biography and Artist Details]
```

---

## Technology Stack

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

## Running the Project

### Flutter application

```bash
cd frontend
flutter pub get
flutter run
```

Backend address for an Android emulator:

```text
http://10.0.2.2:8000/predict
```

### Backend

```bash
cd backend
python -m uvicorn app:app --reload
```

The backend requires the following files inside the `backend` directory:

```text
art_identifier_model.keras
artist_encoder.pkl
genre_columns.pkl
artists.csv
```

---

## Model Note

The trained `art_identifier_model.keras` file is not included because of its large size.

The repository contains the data-preparation scripts, EfficientNetB3 training code, FastAPI service, and Flutter mobile interface.

To reproduce the model, prepare the dataset and run:

```bash
python analysis.py
python dataPreparation.py
python train_model.py
```

---

## Limitations

- Trained model weights are not included.
- The Flutter interface can run without the model, but real predictions cannot be generated.
- This is an educational and portfolio prototype, not a production system.
- Prediction quality depends on the dataset and retraining process.

---

## Goal

This project demonstrates how an image-classification model can be connected to a mobile application through a simple API-based full-stack workflow.
