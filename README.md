# Akış

<img src="static/logo.webp" width="88" alt="Akış logosu">

Akış, kendi cihazında çalışan Türkçe bir video indirme uygulamasıdır. YouTube, Instagram, TikTok, Vimeo veya Dailymotion bağlantısını yapıştır. Uygulama platformu alan adından tanır. Kalite sınırını seçip **İndir** düğmesine bas. Yalnızca kendi videolarını veya indirme iznin olan içerikleri kaydet.

- Sistem teması açık veya koyu olduğunda arayüz uyum sağlar. Hareket azaltma tercihi animasyonları kapatır.
- Uygulama videoyu doğrudan indirme dizinindeki **Akis** klasörüne kaydeder. Tam yolu ekranda gösterir.
- 480p, 720p, 1080p, 1440p ve 2160p üst sınırları yatay ve dikey videolara uygulanır. Uygulama çözünürlüğü yapay olarak artırmaz.
- İndirme motoru uygun akışlarda dört parçayı paralel alır. Hız, kaynak ve bağlantıya göre değişir. Ayrı ses ve video akışları FFmpeg ile MKV dosyasında birleşir. Birleşik akışlar kendi biçiminde kaydedilebilir.
- **Yerel yükle** sekmesi MP4, WebM ve MOV dosyalarını projenin `uploads/` dizinine kopyalar. Sadece bu sekmede 500 MiB sınırı vardır.

## Kurulum

Bu dalı **Code → Download ZIP** ile indirip çıkar. Terminali `app.py` dosyasının bulunduğu klasörde aç. Python 3.11 veya 3.12, FFmpeg (ffprobe dahil) ve YouTube desteği için Deno veya güncel Node.js gerekir. Uygulama yt-dlp kullanır.

### Windows 11 · PowerShell

Eksik araçları kurmak için aşağıdaki komutları kullan.

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id DenoLand.Deno
```

PowerShell'i yeniden açıp proje klasöründe çalıştır.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -U -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

### Linux

Dağıtımına uygun komutla Python, FFmpeg ve Node.js kur. Node.js 22 veya üzerini kullan.

```bash
# Arch Linux
sudo pacman -S --needed python ffmpeg nodejs
# Debian / Ubuntu
sudo apt install python3 python3-venv ffmpeg nodejs
# Fedora
sudo dnf install python3 ffmpeg-free nodejs
```

Ardından proje klasöründe çalıştır.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -U -r requirements.txt
.venv/bin/python app.py
```

### Android · Termux

Mobil sürüm aynı telefondaki tarayıcıda çalışır. Bağımsız APK veya iOS uygulaması yoktur. Termux'ta depolama iznini ver. Projeyi telefonun özel Termux dizinine indir.

```bash
pkg update
pkg install python python-pip ffmpeg nodejs git
termux-setup-storage
git clone --branch feature/local-video-upload https://github.com/alihidirgunes0038-cloud/video-yukleyici.git
cd video-yukleyici
python -m pip install -U yt-dlp yt-dlp-ejs
python app.py
```

Paylaşılan depolama izni verilirse videolar **Download/Akis** içine kaydedilir. İzin verilmezse uygulama Termux içindeki Downloads dizinini kullanır. İndirme boyunca Termux'u açık tut.

## Kullanım ve sınırlar

1. Sunucu çalışırken aynı cihazda [http://127.0.0.1:8000](http://127.0.0.1:8000) adresini aç. Tarayıcının menüsünden ana ekrana kısayol ekleyebilirsin.
2. Video bağlantısını kopyala. **Yapıştır** düğmesi için pano izni gerekebilir. Elle yapıştırmak da mümkündür. Uygulama arka planda panoyu izlemez.
3. Kaliteyi seçip **İndir** düğmesine bas. Aynı anda tek işlem çalışır. Sunucuyu durdurmak için indirme bitince terminalde Ctrl+C kullan.
4. Daha sonra tekrar açmak için kurulum bölümündeki son komutu proje dizininde çalıştır.

Özel hesaplar, canlı yayınlar, DRM, platform kısıtları, oturum isteyen içerikler ve çözünürlüğü bildirilmeyen videolar indirmeyi engelleyebilir. Site değişikliklerinde yt-dlp kurulum komutunu yeniden çalıştır. Bu yerel sunucuyu internete açma.

## Testler

Proje dizininde uygulamayı başlattığın Python ile `-m unittest discover -s tests -v` çalıştır. Testler dış platformlara bağlantı kurmaz.
