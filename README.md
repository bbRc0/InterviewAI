# InterviewAI

**[Canlı mülakatı başlat](https://interviewai-bbrc0.streamlit.app/)** · Kurulum veya kullanıcı hesabı gerekmez. Canlı değerlendirmeler ortak Gemini kotasını kullanır. Kota dolduğunda **Örnek sonucu incele** seçeneği kullanılabilir.

Türkçe teknik mülakat provası yapmak isteyenler için yazılı soru ve geri bildirim uygulaması. Bir pozisyon ve seviye seçin, cevabınızı yazın ve dört ölçütün her biri için gerekçeli sonuç alın. Puan 4’ün altındaysa eksik kalan beceriyi yeni bir soruda çalışabilirsiniz. İki puan ayrı saklanır.

**[Proje raporu (PDF)](InterviewAI_Proje_Raporu.pdf)** · [Ayrıntılı rapor ve deney günlüğü](PROJE.md) · [Sistem promptları](prompts/) · [Deney kayıtları](test_sonuclari/) · [Örnek puanlama](test_sonuclari/18_ayri_puan.json)

![InterviewAI’da altı pozisyon ve üç seviyeden seçim yapılabilen hazırlık ekranı](InterviewAI.png)

## İlk deneme

Uygulama açıldığında **Örnek sonucu incele** seçeneğiyle kayıtlı bir Gemini yanıtını görüntüleyin. Bu örnekte ilk cevap 2/4, takip cevabı 4/4 almıştır. Kayıtlı örnek hesap, API anahtarı veya model isteği gerektirmez.

Canlı prova için pozisyon ve seviye seçerek **Mülakatı başlat** düğmesine basın. Açıklama veya kod yazabilirsiniz. Kod çalıştırılmaz. Yanıt metni Gemini’ye gönderilir. Kişisel veri, gerçek parola veya şirket sırrı paylaşmayın. **Geçmiş**, son 10 provayı yalnızca mevcut oturum boyunca gösterir. Sayfa yenilendiğinde geçmiş silinir.

## Yerel kurulum

Python 3.11 veya üzeri gerekir. Python 3.13 ile test edildi. Depoyu ZIP olarak indirip açabilir veya Git ile kopyalayabilirsiniz.

```bash
git clone https://github.com/bbRc0/InterviewAI.git
cd InterviewAI
python -m venv .venv
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\InterviewAI.cmd
```

**macOS ve Linux**

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8518
```

Tarayıcı otomatik açılmazsa [yerel uygulamaya](http://127.0.0.1:8518/) gidin.

### Canlı Gemini bağlantısı

Kendi bilgisayarınızda canlı soru üretmek için [Google AI Studio](https://aistudio.google.com/apikey) üzerinden alınan anahtarı `GEMINI_API_KEY` ortam değişkeniyle veya proje kökündeki `.streamlit/secrets.toml` dosyasıyla tanımlayın.

```toml
GEMINI_API_KEY = "BURAYA_KENDI_ANAHTARINIZ"
```

Windows’ta `.\.venv\Scripts\python.exe anahtar_kur.py` ile bağlantıyı deneyip dosyayı oluşturabilirsiniz. Kurulum aracı bir API isteği yapar. Dosyayı GitHub’a eklemeyin. Streamlit Community Cloud için aynı ayarı [Secrets alanında](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management) saklayın. Giriş dosyası `app.py` ve dal `main`.

## Çalışma akışı

| Aşama | Girdi ve işlem | Kod veya prompt |
| --- | --- | --- |
| Soru üretimi | Rol ve seviyeye göre dört beklentili tek senaryo ve ölçütleri oluşturulur. | [Mülakatçı](prompts/12_soru_sistemi.txt) |
| Kontrol | Editör taslağı onaylar, düzeltir veya reddeder. | [Editör](prompts/14_kontrol_sistemi.txt) |
| Değerlendirme | Her ölçüte 0 veya 1 puan ve bir gerekçe verilir. Python toplamı doğrular. | [Puanlama](prompts/18_puanlama.txt) · [Doğrulama](degerlendirme.py) |
| Takip | İlk puan eksikse model aynı yanıtta yeni soru ve ölçütler hazırlar. Sadece yeni cevap ayrı puanlanır. | [Takip](prompts/18_takip.txt) · [Akış](mulakat.py) |

Gemini 3.1 Flash-Lite kullanılır. Normal akışta ilk sonuç üç istek, takip cevabı bir ek istek kullanır. Ret veya geçici servis hatası ek istek gerektirebilir. Kota ve zaman aşımında uyarı gösterilir. Değerlendirme hatalı olabilir. Uygulama bireysel çalışma içindir.

## Test ve tekrar

Sanal ortamın Python yorumlayıcısıyla çalıştırın. Windows’ta aşağıdaki `python` yerine `.\.venv\Scripts\python.exe` kullanılabilir.

```bash
python -m unittest discover -v
python 05_senaryolar.py
python 06_kriter_deneyi.py
python 07_kontrol_deneyi.py
```

Bu komutlar çevrimdışıdır. İlk komut 18 otomatik testi, diğerleri kayıtlı senaryoları, ölçüt üretimini ve editör kararlarını inceler. `--canli` seçeneği yalnızca eksik deney kayıtlarını tamamlar. `01`–`04` numaralı dosyalar önceki prompt deneyleridir ve gerçek istek gönderir. Güncel web akışı [app.py](app.py) ile başlar. [Arayüz](web/) bileşenleri tarayıcıda, [Gemini bağlantısı](gemini.py) sunucuda çalışır.
