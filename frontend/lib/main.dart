import 'dart:convert';
import 'dart:io'; // 'File' sınıfı için gerekli
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart'; // Kamerayı/Galeriyi açmak için
import 'package:http_parser/http_parser.dart'; // MediaType için gerekli

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Sanat Eseri Tanıma',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: const ColorScheme.dark(
          primary: Color.fromARGB(255, 180, 150, 120), // Lüks bronz
          secondary: Color.fromARGB(255, 140, 115, 85), // Derin bronz
          tertiary: Color.fromARGB(255, 100, 80, 60), // Koyu bronz
          surface: Color.fromARGB(255, 30, 28, 26), // Yumuşak koyu gri
          onPrimary: Color.fromARGB(255, 245, 240, 235),
          onSecondary: Color.fromARGB(255, 235, 230, 220),
          onTertiary: Colors.white70,
          onSurface: Color.fromARGB(255, 235, 230, 220),
          brightness: Brightness.dark,
        ),
        scaffoldBackgroundColor: const Color.fromARGB(255, 18, 16, 14),
        cardTheme: CardThemeData(
          elevation: 8,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
          ),
          color: const Color.fromARGB(255, 30, 28, 26),
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: const Color.fromARGB(255, 180, 150, 120),
            foregroundColor: const Color.fromARGB(255, 245, 240, 235),
            padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
            elevation: 4,
          ),
        ),
        textTheme: const TextTheme(
          displayLarge: TextStyle(
            fontSize: 24,
            fontWeight: FontWeight.w700,
            letterSpacing: 1,
            color: Color.fromARGB(255, 245, 240, 235),
          ),
          headlineMedium: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w600,
            letterSpacing: 0.5,
            color: Color.fromARGB(255, 245, 240, 235),
          ),
          bodyLarge: TextStyle(
            fontSize: 14,
            color: Color.fromARGB(255, 215, 210, 200),
            height: 1.5,
          ),
        ),
        useMaterial3: true,
      ),
      home: const ArtIdentifierHome(),
    );
  }
}

class ArtIdentifierHome extends StatefulWidget {
  const ArtIdentifierHome({super.key});

  @override
  State<ArtIdentifierHome> createState() => _ArtIdentifierHomeState();
}

class _ArtIdentifierHomeState extends State<ArtIdentifierHome> {
  // Artık 'assetPath' (String) değil, 'File' (Dosya) tipinde bir değişken tutuyoruz
  File? _image; // Seçilen resim dosyası
  Map<String, dynamic>? _result; // API'den gelen JSON sonucu
  bool _isLoading = false; // Yükleniyor mu?
  String? _error; // Hata mesajı

  // !!!!!!!!!!!!!!!!!!!!!!! ÇOK ÖNEMLİ !!!!!!!!!!!!!!!!!!!!!!!
  // Android emülatöründen bilgisayarının 'localhost'una (127.0.0.1) erişmek için
  // '10.0.2.2' IP adresini kullanmalısın.
  final String _apiUrl = 'http://10.0.2.2:8000/predict';
  // !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

  // Kameradan/Galeriden resim seçme fonksiyonu
  Future<void> _pickImage(ImageSource source) async {
    try {
      final XFile? pickedFile = await ImagePicker().pickImage(source: source);
      if (pickedFile != null) {
        setState(() {
          _image = File(pickedFile.path);
          _result = null; // Eski sonucu temizle
          _error = null; // Eski hatayı temizle
        });
      }
    } catch (e) {
      setState(() {
        _error = "Resim seçilemedi: $e";
      });
    }
  }

  // Resmi API'ye yükleyen fonksiyon
  Future<void> _uploadImage() async {
    if (_image == null) return;

    setState(() {
      _isLoading = true;
      _error = null;
      _result = null;
    });

    try {
      var request = http.MultipartRequest('POST', Uri.parse(_apiUrl));

      // Varlıktan (Asset) yükleme yerine Dosya (File) yükleme
      var multipartFile = await http.MultipartFile.fromPath(
        'file', // app.py'nin beklediği alan adı 'file'
        _image!.path, // Seçilen dosyanın yolu
        contentType: MediaType(
          'image',
          'jpeg',
        ), // Resim tipini belirt (veya png)
      );

      request.files.add(multipartFile);
      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        setState(() {
          _result = jsonDecode(utf8.decode(response.bodyBytes));
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = "API Hatası: ${response.statusCode} - ${response.body}";
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error =
            "Sunucuya bağlanılamadı. API'nin (app.py) çalıştığından ve IP adresinin (_apiUrl) doğru olduğundan emin misin?\n\nHata: $e";
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.museum_outlined,
              size: 24,
              color: Theme.of(context).colorScheme.primary,
            ),
            const SizedBox(width: 12),
            const Text(
              'Müze Rehberi',
              style: TextStyle(
                fontWeight: FontWeight.w600,
                letterSpacing: 1,
                fontSize: 18,
              ),
            ),
          ],
        ),
        centerTitle: true,
        backgroundColor: const Color.fromARGB(255, 18, 16, 14),
        elevation: 0,
      ),
      body: Container(
        decoration: const BoxDecoration(
          color: Color.fromARGB(255, 18, 16, 14),
        ),
        child: SingleChildScrollView(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(20.0),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: <Widget>[
                  const SizedBox(height: 30),
                  // Başlık
                  FadeTransition(
                    opacity: AlwaysStoppedAnimation(_image == null ? 1.0 : 0.2),
                    child: Column(
                      children: [
                        Text(
                          'Resim Seçin',
                          style: Theme.of(context).textTheme.headlineMedium,
                        ),
                        const SizedBox(height: 20),
                        // Kamera/Galeri butonları
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                          children: [
                            _buildActionButton(
                              context: context,
                              onPressed: () => _pickImage(ImageSource.gallery),
                              icon: Icons.photo_library_rounded,
                              label: 'Galeri',
                              color: Theme.of(context).colorScheme.secondary,
                            ),
                            _buildActionButton(
                              context: context,
                              onPressed: () => _pickImage(ImageSource.camera),
                              icon: Icons.camera_alt_rounded,
                              label: 'Kamera',
                              color: Theme.of(context).colorScheme.primary,
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 30),

                  // Seçilen Resmi Gösterme Alanı
                  ScaleTransition(
                    scale: AlwaysStoppedAnimation(_image == null ? 0.9 : 1.0),
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 400),
                      curve: Curves.easeOut,
                      width: 320,
                      height: 320,
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(24),
                        boxShadow: _image == null
                            ? []
                            : [
                                BoxShadow(
                                  color: Theme.of(context)
                                      .colorScheme
                                      .primary
                                      .withValues(alpha: 0.3),
                                  blurRadius: 20,
                                  spreadRadius: 4,
                                ),
                              ],
                        border: Border.all(
                          color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.3),
                          width: 2,
                        ),
                        color: Theme.of(context).colorScheme.surface,
                      ),
                      child: _image == null
                          ? Center(
                              child: Column(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Icon(
                                    Icons.image_outlined,
                                    size: 60,
                                    color: Theme.of(context).colorScheme.secondary.withValues(alpha: 0.5),
                                  ),
                                  const SizedBox(height: 16),
                                  Text(
                                    'Resim seçin',
                                    style: TextStyle(
                                      color: Theme.of(context).colorScheme.secondary.withValues(alpha: 0.7),
                                      fontSize: 14,
                                    ),
                                  ),
                                ],
                              ),
                            )
                          : ClipRRect(
                              borderRadius: BorderRadius.circular(22),
                              child: Image.file(_image!, fit: BoxFit.cover),
                            ),
                    ),
                  ),
                  const SizedBox(height: 30),

                  // Yükleme Butonu
                  if (_image != null && !_isLoading)
                    ElevatedButton.icon(
                      onPressed: _uploadImage,
                      icon: const Icon(Icons.auto_awesome_rounded, size: 22),
                      label: const Text(
                        'Analiz Et',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 32,
                          vertical: 16,
                        ),
                      ),
                    ),

                  // Yükleniyor Animasyonu
                  if (_isLoading) _buildLoadingScreen(),
                  const SizedBox(height: 30),

                  // Hata Mesajı Alanı
                  if (_error != null)
                    Card(
                      child: Container(
                        padding: const EdgeInsets.all(16.0),
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(20),
                          color: Colors.red.withValues(alpha: 0.15),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              Icons.error_outline_rounded,
                              color: Colors.redAccent,
                              size: 24,
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Text(
                                _error!,
                                style: TextStyle(
                                  color: Colors.redAccent[100],
                                  fontWeight: FontWeight.w500,
                                  fontSize: 14,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),

                  // Sonuç Kartı Alanı
                  if (_result != null)
                    FadeTransition(
                      opacity: AlwaysStoppedAnimation(1.0),
                      child: ScaleTransition(
                        scale: AlwaysStoppedAnimation(1.0),
                        child: _buildResultCard(_result!),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  // Loading Ekranı Widget'ı
  Widget _buildLoadingScreen() {
    return Card(
      child: Container(
        padding: const EdgeInsets.all(32.0),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(20),
          color: Theme.of(context).colorScheme.surface,
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Animasyonlu Ikon
            TweenAnimationBuilder<double>(
              tween: Tween(begin: 0.0, end: 1.0),
              duration: const Duration(milliseconds: 1500),
              builder: (context, value, child) {
                return Transform.scale(
                  scale: 1 + (0.3 * (value - 0.5).abs()) * 2,
                  child: Transform.rotate(
                    angle: value * 0.2,
                    child: Icon(
                      Icons.auto_awesome_rounded,
                      size: 60,
                      color: Theme.of(context).colorScheme.primary,
                    ),
                  ),
                );
              },
            ),
            const SizedBox(height: 24),
            Text(
              'Analiz Ediliyor...',
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w600,
                color: Theme.of(context).colorScheme.primary,
                letterSpacing: 1,
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              width: 40,
              height: 40,
              child: CircularProgressIndicator(
                strokeWidth: 3,
                valueColor: AlwaysStoppedAnimation<Color>(
                  Theme.of(context).colorScheme.primary,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // Özel Action Butonu Widget'ı
  Widget _buildActionButton({
    required BuildContext context,
    required VoidCallback onPressed,
    required IconData icon,
    required String label,
    required Color color,
  }) {
    return ElevatedButton.icon(
      onPressed: onPressed,
      icon: Icon(icon, size: 22),
      label: Text(label),
      style: ElevatedButton.styleFrom(
        backgroundColor: color,
        foregroundColor: Theme.of(context).colorScheme.onPrimary,
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      ),
    );
  }

  // Sonuç Kartı Widget'ı
  Widget _buildResultCard(Map<String, dynamic> result) {
    if (result['status'] != 'success') {
      return Card(
        color: Colors.red.withValues(alpha: 0.2),
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Text(
            "Model bir hata döndürdü: ${result['message']}",
            style: TextStyle(color: Theme.of(context).colorScheme.error),
            textAlign: TextAlign.center,
          ),
        ),
      );
    }
    String artist = result['predicted_artist'] ?? 'Bilinmiyor';
    double confidence = (result['artist_confidence'] as num?)?.toDouble() ?? 0.0;
    List<dynamic> genres = result['predicted_genres'] ?? [];
    String bio = result['artist_bio_summary'] ?? 'Bilgi yok.';
    String years = result['artist_years'] ?? '...';

    // Güven seviyesine göre renk belirleme
    Color confidenceColor;
    if (confidence > 0.7) {
      confidenceColor = Colors.greenAccent;
    } else if (confidence > 0.4) {
      confidenceColor = Colors.orangeAccent;
    } else {
      confidenceColor = Colors.redAccent;
    }

    return Card(
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(20),
          color: Theme.of(context).colorScheme.surface,
        ),
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Sanatçı adı ve ikon
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.2),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      Icons.person_rounded,
                      color: Theme.of(context).colorScheme.primary,
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      artist,
                      style: Theme.of(context).textTheme.displayLarge?.copyWith(
                            fontSize: 20,
                          ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              // Güven oranı
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                decoration: BoxDecoration(
                  color: confidenceColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(
                    color: confidenceColor.withValues(alpha: 0.3),
                    width: 1.5,
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(
                      Icons.verified_rounded,
                      color: confidenceColor,
                      size: 18,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      "${(confidence * 100).toStringAsFixed(1)}% Güven",
                      style: TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                        color: confidenceColor,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 20),
              _infoTile(context, Icons.palette_rounded, 'Akım(lar)', genres.join(', ')),
              const SizedBox(height: 12),
              _infoTile(context, Icons.calendar_today_rounded, 'Dönem', years),
              const SizedBox(height: 12),
              _infoTile(context, Icons.auto_stories_rounded, 'Özet Bilgi', bio),
            ],
          ),
        ),
      ),
    );
  }

  // Bilgi Satırı Widget'ı
  Widget _infoTile(
    BuildContext context,
    IconData icon,
    String title,
    String subtitle,
  ) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.2),
          width: 1,
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.2),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(
              icon,
              color: Theme.of(context).colorScheme.primary,
              size: 20,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0.5,
                    color: Theme.of(context).colorScheme.primary,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subtitle,
                  style: TextStyle(
                    fontSize: 14,
                    color: Theme.of(context).colorScheme.secondary,
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
