import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import pickle
import os

# --- 1. GEREKLİ DOSYALARI YÜKLE ---

print("Model ve yardımcı dosyalar yükleniyor...")
# Model
try:
    model = load_model("art_identifier_model.keras")
except Exception as e:
    print(f"HATA: 'art_identifier_model.keras' yüklenemedi. Dosya mevcut mu? Hata: {e}")
    exit()

# Sanatçı (Artist) Anahtarı
try:
    with open('artist_encoder.pkl', 'rb') as f:
        artist_encoder = pickle.load(f)
except FileNotFoundError:
    print("HATA: 'artist_encoder.pkl' bulunamadı.")
    exit()

# Akım (Genre) Sütunları
try:
    with open('genre_columns.pkl', 'rb') as f:
        genre_columns = pickle.load(f)
except FileNotFoundError:
    print("HATA: 'genre_columns.pkl' bulunamadı.")
    exit()

# Biyografi vb. için orijinal CSV
try:
    metadata_df = pd.read_csv("artists.csv")
except FileNotFoundError:
    print("HATA: 'artists.csv' bulunamadı.")
    exit()
    
print("Tüm dosyalar başarıyla yüklendi.")

# --- 2. TAHMİN FONKSİYONU ---

def predict_art(image_path):
    # a. Resmi yükle ve boyutlandır (Eğitimdekiyle AYNI olmalı)
    try:
        img = image.load_img(image_path, target_size=(224, 224))
    except Exception as e:
        print(f"HATA: Resim dosyası okunamadı: {image_path} - Hata: {e}")
        return

    # b. Resmi modelin istediği formata (numpy array) getir
    img_array = image.img_to_array(img)
    
    # c. Modeli normalize et (Eğitimdekiyle AYNI olmalı)
    img_array = tf.keras.applications.efficientnet.preprocess_input(img_array)
    
    # d. Modele "batch" (grup) olarak sun (1 resimlik bir grup)
    img_batch = np.expand_dims(img_array, axis=0)

    # e. Tahmini yap!
    print(f"'{os.path.basename(image_path)}' resmi analiz ediliyor...")
    predictions = model.predict(img_batch)
    
    artist_preds = predictions[0]
    genre_preds = predictions[1]

    # --- 3. SONUÇLARI YORUMLA ---
    
    # Görev 1: Sanatçı (Artist) Sonuçları
    # En yüksek skoru alan tahminin index'ini bul (örn: 48)
    artist_index = np.argmax(artist_preds[0])
    # Index'i isme dönüştür (örn: "Vincent van Gogh")
    predicted_artist_name = artist_encoder.inverse_transform([artist_index])[0]
    artist_confidence = np.max(artist_preds[0])

    # Görev 2: Akım (Genre) Sonuçları (Multi-Label)
    # Skoru %30'un (%0.3) üzerinde olan tüm akımları "pozitif" say
    genre_threshold = 0.3
    predicted_genre_indices = np.where(genre_preds[0] > genre_threshold)[0]
    
    # Index'leri isimlere dönüştür
    predicted_genres = []
    if len(predicted_genre_indices) > 0:
        for idx in predicted_genre_indices:
            # 'genre_Cubism' -> 'Cubism'
            genre_name = genre_columns[idx].replace('genre_', '')
            predicted_genres.append(genre_name)
    else:
        # Hiçbiri %30'u geçemezse en yüksek olanı al
        best_genre_index = np.argmax(genre_preds[0])
        genre_name = genre_columns[best_genre_index].replace('genre_', '')
        predicted_genres.append(f"{genre_name} (düşük güven)")

    # f. CSV'den ekstra bilgileri çek
    matches = metadata_df[metadata_df['name'] == predicted_artist_name]
    if matches.empty:
        years, nationality, bio_summary = "Bilinmiyor", "Bilinmiyor", "Ek bilgi yok."
    else:
        artist_info = matches.iloc[0]
        years = artist_info['years']
        nationality = artist_info['nationality']
        bio = str(artist_info['bio']) if pd.notna(artist_info['bio']) else ""
        bio_summary = bio.split('.')[0] + "." if bio else "Bilgi yok."

    # g. Sonuçları yazdır
    print("\n--- TAHMİN SONUÇLARI ---")
    print(f"Sanatçı: {predicted_artist_name} (%{artist_confidence*100:.2f} güvenle)")
    print(f"Akım(lar): {', '.join(predicted_genres)}")
    print(f"Dönem: {years}")
    print(f"Milliyet: {nationality}")
    print(f"Biyografi (Özet): {bio_summary}")
    print("-------------------------\n")


# --- BURAYI DEĞİŞTİR ---
# Test etmek için bir resmin dosya yolunu yaz
# Eğitim setinden bir resim seçebilirsin (örn: .../images/images/Vincent_van_Gogh/...)
TEST_IMAGE_PATH = "C:/Users/ASUS/Desktop/TezCalismalar/artworks/images/images/Pablo_Picasso/Pablo_Picasso_1.jpg"
# VEYA
# TEST_IMAGE_PATH = "C:/Users/ASUS/Desktop/TezCalismalar/artworks/images/images/Pablo_Picasso/Pablo_Picasso_1.jpg"

if __name__ == "__main__":
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"HATA: Test resmi bulunamadı: {TEST_IMAGE_PATH}")
    else:
        predict_art(TEST_IMAGE_PATH)