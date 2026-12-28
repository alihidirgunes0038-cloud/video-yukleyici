# Video Yükleyici

Tarayıcıda seçtiğin videoyu aynı bilgisayardaki `uploads/` klasörüne kopyalayan, Türkçe arayüzlü bir uygulama. Video başka bir hizmete gönderilmez. Özgün dosyan yerinde kalır.

## Kurulum

Python 3.10 veya daha yeni bir sürüm önerilir. Ek Python paketi gerekmez.

1. GitHub'da uygulama dosyalarını içeren dalı seç. **Code → Download ZIP** ile indir ve arşivi çıkar.
2. `app.py` dosyasının bulunduğu klasörde bir terminal aç.
3. İşletim sistemine uygun komutu çalıştır.

| Sistem | Başlatma | Testleri çalıştırma |
| --- | --- | --- |
| Windows (PowerShell) | `py -3 app.py` | `py -3 -m unittest discover -s tests -v` |
| Linux / macOS | `python3 app.py` | `python3 -m unittest discover -s tests -v` |

Tarayıcıda [http://127.0.0.1:8000](http://127.0.0.1:8000) adresini aç. Uygulamayı kullandığın sürece terminal açık kalsın. Durdurmak için terminalde **Ctrl+C** tuşlarına bas.

## İlk yükleme

1. **Dosya seç** düğmesiyle bir MP4, WebM veya MOV seç ya da videoyu kutuya sürükle.
2. Dosya adını kontrol et ve **Yükle** düğmesine bas.
3. “Kaydedildi” mesajı gelince proje klasöründeki `uploads/` dizinini aç. Uygulama bu dizini ilk yüklemede oluşturur.

Tek seferde bir dosya yüklenebilir. Üst sınır 500 MiB'dir. Aynı isimde bir dosya varsa mevcut kopya korunur. Yeni dosyaya farklı bir ad vererek tekrar deneyebilirsin.

## Kapsam

- Sunucu yalnızca `127.0.0.1` üzerinde dinler. Bu sürüm kişisel, yerel kullanım içindir.
- Uygulama uzantıyı ve dosya başlığını kontrol eder. Videonun tamamının oynatılabildiğini doğrulamaz. Bazı eski MOV dosyaları reddedilebilir.
- Yüklenen dosyalar Git takibinin dışındadır. Proje klasörünü silmeden önce saklamak istediğin videoları başka bir yere kopyala.
- Sayfa açılmazsa terminalde sunucunun çalıştığını ve 8000 numaralı bağlantı noktasının boş olduğunu kontrol et. HTML dosyasını doğrudan açmak yerine yukarıdaki adresi kullan.
