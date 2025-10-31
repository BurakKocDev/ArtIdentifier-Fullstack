import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.models import Model
from tensorflow.keras.applications import EfficientNetB3
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import pickle

print(f"--- Adım 1: Tam Model Eğitimi (Ortam: art_project) ---")
print(f"TensorFlow Sürümü: {tf.__version__} (Bu sürümle uyumlu .keras dosyası üretilecek)")

# --- 1. AYARLAR VE VERİ YÜKLEME ---
IMG_SIZE = (224, 224)
BATCH_SIZE = 32

print("Veri yükleniyor: final_processed_dataset.pkl")
try:
    data_df = pd.read_pickle("final_processed_dataset.pkl")
except FileNotFoundError:
    print("HATA: 'final_processed_dataset.pkl' bulunamadı.")
    print("ÇÖZUM: 'dataPreparation.py' (Adım 2) script'ini tekrar çalıştırmanız gerekebilir.")
    exit()

print(f"Toplam {len(data_df)} kayıt model eğitimi için yüklendi.")

# --- 2. ÇIKTILARI (LABELS) HAZIRLAMA ---
artist_encoder = LabelEncoder()
data_df['artist_encoded'] = artist_encoder.fit_transform(data_df['artist'])
NUM_ARTISTS = len(artist_encoder.classes_)
print(f"Sanatçı görevi (Artist): {NUM_ARTISTS} sınıf bulundu.")

genre_columns = [col for col in data_df.columns if col.startswith('genre_')]
NUM_GENRES = len(genre_columns)
print(f"Akım görevi (Genre): {NUM_GENRES} etiket (label) bulundu.")

train_df, val_df = train_test_split(data_df, test_size=0.2, random_state=42)
print(f"Eğitim seti: {len(train_df)}, Doğrulama seti: {len(val_df)}")

# --- 3. VERİ YÜKLEME PİPELINE'I (tf.data) ---
def load_and_preprocess_image(file_path):
    img = tf.io.read_file(file_path)
    img = tf.image.decode_jpeg(img, channels=3)
    img = tf.image.resize(img, [IMG_SIZE[0], IMG_SIZE[1]])
    img = tf.keras.applications.efficientnet.preprocess_input(img)
    return img

def build_dataset(df):
    file_paths = df['file_path'].values
    labels_artist = tf.keras.utils.to_categorical(
        df['artist_encoded'].values, num_classes=NUM_ARTISTS
    )
    labels_genre = df[genre_columns].values.astype('float32')
    
    path_ds = tf.data.Dataset.from_tensor_slices(file_paths)
    image_ds = path_ds.map(load_and_preprocess_image, num_parallel_calls=tf.data.AUTOTUNE)
    label_ds = tf.data.Dataset.from_tensor_slices(
        {"artist_output": labels_artist, "genre_output": labels_genre}
    )
    ds = tf.data.Dataset.zip((image_ds, label_ds))
    ds = ds.shuffle(buffer_size=len(df))
    ds = ds.batch(BATCH_SIZE)
    ds = ds.prefetch(buffer_size=tf.data.AUTOTUNE)
    return ds

train_ds = build_dataset(train_df)
val_ds = build_dataset(val_df)
print("tf.data pipeline'ı oluşturuldu.")

# --- 4. MULTI-TASK MODEL MİMARİSİ ---
def build_model(num_artists, num_genres):
    base_model = EfficientNetB3(
        include_top=False, 
        weights='imagenet', 
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3)
    )
    base_model.trainable = False 
    
    inputs = layers.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
    x = base_model(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    
    artist_head = layers.Dense(256, activation='relu')(x)
    artist_head = layers.Dropout(0.5)(artist_head)
    artist_output = layers.Dense(num_artists, activation='softmax', name='artist_output')(artist_head)

    genre_head = layers.Dense(256, activation='relu')(x)
    genre_head = layers.Dropout(0.5)(genre_head)
    genre_output = layers.Dense(num_genres, activation='sigmoid', name='genre_output')(genre_head)

    model = Model(
        inputs=inputs, 
        outputs=[artist_output, genre_output], 
        name="ArtIdentifier_MultiTask"
    )
    return model, base_model

model, base_model = build_model(NUM_ARTISTS, NUM_GENRES)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss={'artist_output': 'categorical_crossentropy', 'genre_output': 'binary_crossentropy'},
    metrics={'artist_output': 'accuracy', 'genre_output': [tf.keras.metrics.Precision(name='precision'), tf.keras.metrics.Recall(name='recall')]},
    loss_weights={'artist_output': 1.0, 'genre_output': 1.0}
)
model.summary()

# --- 5. MODELİ EĞİTME (AŞAMA 1: HIZLI KISIM) ---
print("\nModelin ilk aşama eğitimi başlıyor (Sadece 'kafa'lar eğitilecek)...")
history = model.fit(
    train_ds,
    epochs=5,
    validation_data=val_ds
)

# --- 6. İNCE AYAR (AŞAMA 2: 2 SAATLİK YAVAŞ KISIM) ---
print("\nModelin ikinci aşama eğitimi başlıyor (İnce Ayar / Fine-Tuning)...")
base_model.trainable = True 

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
    loss={'artist_output': 'categorical_crossentropy', 'genre_output': 'binary_crossentropy'},
    metrics={'artist_output': 'accuracy', 'genre_output': [tf.keras.metrics.Precision(name='precision'), tf.keras.metrics.Recall(name='recall')]},
    loss_weights={'artist_output': 1.0, 'genre_output': 1.0}
)

history_fine = model.fit(
    train_ds,
    epochs=15, # 5'ten 15'e kadar (toplam 10 epoch ince ayar)
    initial_epoch=history.epoch[-1],
    validation_data=val_ds
)

# --- 7. MODELİ KAYDETME (MODERN FORMAT) ---
print("\nEğitim tamamlandı. Model ('Yeni Stil' .keras formatında) kaydediliyor...")
model.save("art_identifier_model.keras")

# API için etiketleri kaydet
with open('artist_encoder.pkl', 'wb') as f:
    pickle.dump(artist_encoder, f)
with open('genre_columns.pkl', 'wb') as f:
    pickle.dump(genre_columns, f)

print("Başarılı! 'art_identifier_model.keras' (Tam Sürüm) dosyası oluşturuldu.")
print("Artık API'yi (app.py) çalıştırabilirsiniz.")

