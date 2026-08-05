import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow import keras
# Normalizasyon katmanını tanıması için bu import GEREKLİ
from tensorflow.keras.applications import efficientnet 
from tensorflow.keras.preprocessing import image
import pickle
import os
import io
from PIL import Image

# FastAPI kütüphanelerini import et
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# --- 1. GLOBAL DEĞİŞKENLER VE MODEL YÜKLEME ---
model = None
artist_encoder = None
genre_columns = None
metadata_df = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"--- API ({os.getenv('CONDA_DEFAULT_ENV', 'Bilinmeyen')} ortamı) Başlatılıyor ---")
    global model, artist_encoder, genre_columns, metadata_df

    # 1. Etiketleri ve CSV'yi yükle
    try:
        with open('artist_encoder.pkl', 'rb') as f:
            artist_encoder = pickle.load(f)
        print("OK: 'artist_encoder.pkl' yüklendi.")

        with open('genre_columns.pkl', 'rb') as f:
            genre_columns = pickle.load(f)
        print("OK: 'genre_columns.pkl' yüklendi.")
        
        metadata_df = pd.read_csv("artists.csv")
        print("OK: 'artists.csv' yüklendi.")
    except FileNotFoundError as e:
        print(f"HATA: Gerekli .pkl veya .csv dosyası bulunamadı. {e}")
        raise RuntimeError(f"Gerekli dosya bulunamadı: {e}") from e
        
    # 2. Modeli .keras formatında yükle
    print("Model (art_identifier_model.keras) yükleniyor...")
    try:
        # Bu, hem mimariyi hem ağırlıkları tek seferde hatasız yükler
        model = tf.keras.models.load_model("art_identifier_model.keras")
        print("OK: 'art_identifier_model.keras' başarıyla yüklendi.")
    except Exception as e:
        print(f"KRİTİK HATA: 'art_identifier_model.keras' modeli yüklenemedi. Hata: {e}")
        print(f"ÇÖZÜM: 'train_model.py' script'ini ({os.getenv('CONDA_DEFAULT_ENV')}) ortamında yeniden çalıştırmanız gerekebilir.")
        raise RuntimeError(f"Model yüklenemedi: {e}") from e

    print("--- API Başarıyla Yüklendi ve Hazır! ---")
    yield
    print("API kapatılıyor.")


# --- 2. TAHMİN FONKSİYONU ---
def process_and_predict(pil_image):
    try:
        img = pil_image.resize((224, 224))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img_array = image.img_to_array(img)
        # efficientnet.preprocess_input kullandığımızdan emin olalım
        img_array = efficientnet.preprocess_input(img_array)
        img_batch = np.expand_dims(img_array, axis=0)
        
        predictions = model.predict(img_batch)
        
        artist_preds = predictions[0]
        genre_preds = predictions[1]

        artist_index = np.argmax(artist_preds[0])
        predicted_artist_name = artist_encoder.inverse_transform([artist_index])[0]
        artist_confidence = float(np.max(artist_preds[0]))

        genre_threshold = 0.3
        predicted_genre_indices = np.where(genre_preds[0] > genre_threshold)[0]
        predicted_genres = []
        
        if len(predicted_genre_indices) > 0:
            for idx in predicted_genre_indices:
                genre_name = genre_columns[idx].replace('genre_', '')
                predicted_genres.append(genre_name)
        else:
            best_genre_index = np.argmax(genre_preds[0])
            genre_name = genre_columns[best_genre_index].replace('genre_', '')
            predicted_genres.append(f"{genre_name} (düşük güven)")

        matches = metadata_df[metadata_df['name'] == predicted_artist_name]
        if matches.empty:
            artist_years = "Bilinmiyor"
            artist_nationality = "Bilinmiyor"
            artist_bio_summary = "Bu sanatçı için ek bilgi bulunamadı."
        else:
            artist_info = matches.iloc[0]
            artist_years = str(artist_info['years'])
            artist_nationality = str(artist_info['nationality'])
            bio = str(artist_info['bio']) if pd.notna(artist_info['bio']) else ""
            artist_bio_summary = bio.split('.')[0] + "." if bio else "Bilgi yok."
        
        return {
            "status": "success",
            "predicted_artist": predicted_artist_name,
            "artist_confidence": artist_confidence,
            "predicted_genres": predicted_genres,
            "artist_years": artist_years,
            "artist_nationality": artist_nationality,
            "artist_bio_summary": artist_bio_summary
        }
    except Exception as e:
        print(f"Tahmin sırasında hata: {e}")
        return {"status": "error", "message": f"Model tahmini sırasında bir hata oluştu: {e}"}


# --- 3. API ENDPOINT'LERİ ---
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Art Identifier API'sine hoş geldiniz! Tahmin için /docs adresine gidin."}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    contents = await file.read()
    try:
        pil_image = Image.open(io.BytesIO(contents))
    except Exception as e:
        return {"status": "error", "message": f"Resim dosyası okunamadı: {e}"}

    if pil_image.mode == 'RGBA':
        pil_image = pil_image.convert('RGB')

    results = process_and_predict(pil_image)
    return results

