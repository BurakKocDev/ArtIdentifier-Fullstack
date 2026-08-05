import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer
import numpy as np

# 1. Adım 1'de oluşturduğumuz (ve düzelttiğimiz) CSV'yi yükle
try:
    master_df = pd.read_csv("master_art_dataset.csv")
except FileNotFoundError:
    print("HATA: 'master_art_dataset.csv' dosyası bulunamadı. Lütfen Adım 1'i (untitled1.py) çalıştırdığınızdan emin olun.")
    exit()

print(f"Yüklendi: {len(master_df)} resim bilgisi.")

# 2. 'Genre' Sütununu Multi-Label için Hazırlama
# 'Impressionism,Post-Impressionism' gibi girdileri ['Impressionism', 'Post-Impressionism'] listesine dönüştür.
# str.split(',') fonksiyonu bunu bizim için yapar.
# Virgülle ayır ve boşlukları temizle (örn: "Impressionism, Post-Impressionism")
master_df['genre_list'] = master_df['genre'].str.split(',').apply(
    lambda genres: [g.strip() for g in genres] if isinstance(genres, list) else []
)

print("\n--- 'Genre' sütunu listelere bölündü (ilk 5) ---")
print(master_df[['genre', 'genre_list']].head())


# 3. MultiLabelBinarizer Kullanımı (İşin Sihirli Kısmı)
# Bu araç, her bir eşsiz akım (genre) için yeni bir sütun oluşturur
# ve o resim o akıma aitse 1, değilse 0 koyar.
mlb = MultiLabelBinarizer()
genre_labels = mlb.fit_transform(master_df['genre_list'])

# Sütun isimlerini al (örn: 'genre_Impressionism', 'genre_Baroque' vb.)
genre_label_columns = [f"genre_{label}" for label in mlb.classes_]

# Bu yeni 0/1'lik sütunları bir DataFrame'e dönüştür
genre_df = pd.DataFrame(genre_labels, columns=genre_label_columns)

print(f"\nToplam {len(mlb.classes_)} eşsiz 'genre' (akım) etiketi bulundu.")
print("Eşsiz etiketler:", mlb.classes_)

# 4. Ana DataFrame ile Yeni Etiketleri Birleştirme
# Orijinal 'file_path', 'artist' sütunlarını al
final_df = master_df[['file_path', 'artist']]
# Yanına yeni 'genre_Impressionism', 'genre_Cubism' vb. sütunları ekle
final_df = pd.concat([final_df, genre_df], axis=1)


# 5. Sonuçları Kaydetme
final_df.to_csv("final_processed_dataset.csv", index=False)
final_df.to_pickle("final_processed_dataset.pkl") # Modellemada daha hızlı okumak için pickle formatı da iyidir.

print("\n--- Son İşlenmiş Veri (İlk 5 Satır) ---")
print(final_df.head())
print(f"\nBaşarılı! Model eğitimi için hazır veri 'final_processed_dataset.csv' olarak kaydedildi.")