import pandas as pd
import os
import glob
import numpy as np

#1.dosya yollarını tanımla
csv_path = "C:/Users/ASUS/Desktop/TezCalismalar/artworks/artists.csv"
images_base_path = "C:/Users/ASUS/Desktop/TezCalismalar/artworks/images/images"

print(f"CSV dosyası okunuyor: {csv_path}")
print(f"Resim klasörü taranıyor: {images_base_path}")

# 2. METADATA (CSV) YÜKLEME VE TEMİZLEME
try:
    metadata_df = pd.read_csv(csv_path)
except FileNotFoundError:
    print(f"HATA: artists.csv dosyası şu yolda bulunamadı: {csv_path}")
    exit()

# Önemli Temizlik Adımları:
# a. 'genre' (akım) sütunundaki boş (NaN) değerleri 'Unknown' olarak doldur.
metadata_df['genre'] = metadata_df['genre'].fillna('Unknown')

# b. 'name' (sanatçı adı) sütunundaki (örn: "Alfred Sisley") isimlendirmeyi,
#    klasör adıyla (örn: "Alfred_Sisley") eşleştirmek için bir anahtar oluşturalım.
metadata_df['artist_folder_key'] = metadata_df['name'].str.replace(' ', '_')

print("--- Metadata (artists.csv) Temizlendi ---")
print(metadata_df[['name', 'artist_folder_key', 'genre']].head())


# 3. TÜM RESİM DOSYALARINI VE ETİKETLERİNİ BULMA
# glob ile .../images/images/*/*.jpg (Sanatçı_Klasörü/Resim.jpg) desenindeki
# tüm dosyaları buluyoruz.
all_image_paths = glob.glob(f"{images_base_path}/*/*.jpg")

if not all_image_paths:
    print(f"HATA: {images_base_path} içinde hiç resim bulunamadı. Klasör yolunu kontrol edin.")
    exit()

print(f"\nToplam {len(all_image_paths)} resim dosyası bulundu.")

# 4. MASTER DATAFRAME'İ OLUŞTURMA
image_data = []
artists_not_in_csv = set() 

for img_path in all_image_paths:
    try:
        # Dosya yolundan klasör adını (yani 'artist_folder_key') çek
        artist_folder_key = os.path.basename(os.path.dirname(img_path))

        # ------------------- YENİ DÜZELTME SATIRI -------------------
        # Encoding hatası olan 'Albrecht Dürer' klasör adlarını düzelt
        if 'Albrecht_Du' in artist_folder_key:
            artist_folder_key = 'Albrecht_Dürer'
        # -------------------------------------------------------------

        # Bu anahtarı kullanarak CSV'den ilgili satırı bul
        artist_info = metadata_df[metadata_df['artist_folder_key'] == artist_folder_key]

        if not artist_info.empty:
            # Bilgileri çek
            artist_name = artist_info.iloc[0]['name']
            genre = artist_info.iloc[0]['genre']
            
            # Master listeye ekle
            image_data.append([img_path, artist_name, genre])
        else:
            # Eğer klasör adı (örn: 'Alfred_Sisley') CSV'de yoksa
            artists_not_in_csv.add(artist_folder_key)

    except Exception as e:
        print(f"Dosya işlenirken hata oluştu: {img_path} - Hata: {e}")

# Son DataFrame'i oluştur
master_df = pd.DataFrame(image_data, columns=['file_path', 'artist', 'genre'])

print("\n--- Oluşturulan Master DataFrame (İlk 5 Satır) ---")
print(master_df.head())

if artists_not_in_csv:
    print("\nUYARI: Şu klasörler artists.csv'de bulunamadı:")
    for artist in artists_not_in_csv:
        print(f"- {artist}")

# 5. VERİ SETİNİN ANALİZİ (Sonraki Adım İçin Kritik)
print("\n--- Veri Seti Analizi ---")
print(f"Toplam {master_df['artist'].nunique()} sanatçı eşleştirildi.")
print(f"Toplam {master_df['genre'].nunique()} farklı akım (genre) bulundu.")

print("\nEn Yaygın 10 Sanatçı:")
print(master_df['artist'].value_counts().head(10))

print("\nEn Yaygın 10 Akım (Genre):")
print(master_df['genre'].value_counts().head(10))

# Bu master_df'i kaydetmek de iyi bir fikir olabilir
master_df.to_csv("master_art_dataset.csv", index=False)
print("\nMaster DataFrame 'master_art_dataset.csv' olarak kaydedildi.")