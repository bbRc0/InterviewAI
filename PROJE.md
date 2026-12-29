# InterviewAI | Prompt Engineering dönem projesi

**Proje raporu ve deney günlüğü** · [Kurulum](README.md) · [Promptlar](prompts/) · [Test kayıtları](test_sonuclari/)

## Problem ve amaç

Teknik mülakata tek başına hazırlanan bir aday, cevabında hangi kısmı doğru anlattığını ve hangi önemli noktayı atladığını fark etmekte zorlanabilir. InterviewAI, adayın yazılı cevaplarına dayanan geri bildirim verir ve eksik kalan konuyu bir takip sorusuyla çalıştırır.

Uygulama kişisel prova içindir. Puan, adayın o soruya verdiği cevabın önceden belirlenmiş ölçütleri ne kadar karşıladığını gösterir.

### Tasarım kararı ve kapsam

Bir adayın yalnızca toplam puanı görmesi, neyi tekrar etmesi gerektiğini anlaması için yeterli olmayabilir. InterviewAI, puanı dört görünür gerekçeye ayırır. Aday örneğin bir bilginin tanımını bildiği hâlde kullanım örneği verememişse takip sorusu eksik beceriye yönelir. İlk sonucun korunması iki denemeyi karşılaştırmayı kolaylaştırır. Uygulama işe alım kararı vermez. Kod yanıtlarını metin olarak inceler.

### Değerlendirme kriterleri ve kanıtlar

| Kriter | Ağırlık | Uygulama ve kanıt |
| --- | ---: | --- |
| Problem tanımı ve özgünlük | 10 | Eksik beceriyi belirleme ve aynı beceriye odaklanan ayrı bir prova. Deney 18 ve 19. |
| Prompt tasarımı | 20 | [Soru](prompts/12_soru_sistemi.txt), [editör](prompts/14_kontrol_sistemi.txt), [puanlama](prompts/18_puanlama.txt) ve [takip](prompts/18_takip.txt) talimatları. |
| Tekniklerin uygulanması | 20 | Zero-shot, Few-shot, Role Prompting, Structured Output ve Prompt Chaining. Deney 1–8, 11–14 ve 18. |
| Test ve çıktı değerlendirme | 15 | [Altı senaryo](test_sonuclari/09_sonuclar.jsonl), [altı pozisyon](test_sonuclari/16_canli.jsonl) ve 18 çevrimdışı test. |
| Prompt optimizasyonu | 15 | Ölçütleri ayrıştırma, yöntem dayatmasını kaldırma ve takip kuralını değiştirme. Deney 1–4, 6–10 ve 17–19. |
| İşlevsellik ve arayüz | 20 | [Streamlit](app.py), [web bileşeni](web/arayuz.js), oturum geçmişi ve [anahtarsız kayıtlı örnek](test_sonuclari/18_ayri_puan.json). |

Ağırlıklar dersin değerlendirme tablosundan alınmıştır. Deneyler geliştirme sırasıyla sunulur. Eski terminal deneylerinin bazı kuralları güncel web sürümünden farklıdır.

## Web uygulamasını çalıştırma

Python 3.11 veya üzeriyle proje klasöründe bir sanal ortam oluşturun. Windows PowerShell için kurulum komutları aşağıdadır.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Canlı mülakat için `.streamlit/secrets.toml` dosyasında kendi Gemini anahtarınızı `GEMINI_API_KEY` adıyla saklayın. Bu dosya Git dışında tutulur. Kayıtlı örneği anahtarsız da inceleyebilirsiniz.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8518
```

Kurulumdan sonra Windows’ta `InterviewAI.cmd` ile de başlatılabilir. Yerel adres [127.0.0.1:8518](http://127.0.0.1:8518).

## Güncel web akışı

Web uygulamasında Python Developer, Frontend Developer, Backend Developer, Data Scientist, Machine Learning Engineer ve Cyber Security Specialist pozisyonları bulunuyor. Her biri Junior, Mid veya Senior seviyesinde seçilebiliyor.

1. Kullanıcı pozisyon ve deneyim seviyesini seçer.
2. Gemini bir teknik soru ve dört ölçüt üretir. Ayrı bir kontrol isteğinin ardından uygulama adaya yalnızca onaylanan veya düzeltilen soruyu gösterir. Ölçütleri kullanıcı cevap verene kadar saklar.
3. Aday cevabını yazar. Uygulama her ölçütü adayın kendi sözlerine dayanarak değerlendirir.
4. İlk puan 4/4 ise tur biter. Aksi durumda ilk eksik beceri için bir takip sorusu sunulur.
5. Prova sonunda aday, güçlü olduğu noktaları ve tekrar etmesi gereken konuları görür.

### Arayüzün çalışma mantığı

`app.py` bir Streamlit uygulamasıdır. [Streamlit bileşeni](https://docs.streamlit.io/develop/api-reference/custom-components/st.components.v2.component) olarak çalışan `web/arayuz.js` kullanıcı seçimlerini ve cevap metnini Python’a iletir. `web/stil.css` ekran düzenini, `web/grafik.js` dekoratif çizimleri oluşturur. Mikrofon kullanılmaz. Model ve kullanıcı metinleri arayüzde gösterilmeden önce HTML özel karakterleri kodlanır.

Soru üretimi ve kontrolü için `soru_uret()`, web arayüzünde puanlama için `turu_puanla()` kullanılır. İlk puan 4/4 ise mülakat biter. Daha düşük puanda tek bir takip sorusu sunulur. İkinci cevap, yalnızca bu sorunun dört ölçütüne göre ayrı puanlanır. İlk puan korunur. Son 10 mülakat oturum belleğinde tutulur. Geçmiş menüsünden kayıtları temizlemek mümkündür. Örnek ekranında Deney 18’in iki bağımsız sonucu yer alır.

![InterviewAI seçim ekranı](InterviewAI.png)

## İlk örnek soru

Python’da list ile tuple arasındaki temel fark nedir? Her biri için bir kullanım örneği ver.

| Ölçüt | Puan |
| --- | ---: |
| Listenin oluşturulduktan sonra değiştirilebildiğini açıklar. | 1 |
| Tuple oluşturulduktan sonra elemanlarının başka değerlerle değiştirilemediğini açıklar. | 1 |
| Liste için uygun bir kullanım örneği verir. | 1 |
| Tuple için uygun bir kullanım örneği verir. | 1 |

**Örnek aday cevabı**  
“List değiştirilebilir, tuple değiştirilemez. Alışveriş sepetindeki ürünleri listede tutarım.”

**Elle belirlenen beklenen sonuç**  
3/4. İki yapının farkı ve liste örneği doğru. Tuple için kullanım örneği eksik. Uygun bir takip sorusu “Tuple kullanmayı tercih edeceğin bir durum söyleyebilir misin?” olabilir.

Bu örnek, ilk model denemesinden önce hazırlandı. İlk değerlendirme sonuçlarını aşağıda beklenen yanıtla karşılaştırdık.

## Deney 1. Örneksiz değerlendirme (Zero-shot)

Gemini 3.1 Flash-Lite’a [ilk prompt](prompts/01_zero_shot.txt) ile soruyu ve aday cevabını gönderdik. Modelden 0 ile 4 arasında bir puan, gerekçe ve takip sorusu istedik. Dört ölçütü, beklenen sonucu ve daha önce puanlanmış cevapları göstermedik.

| Kontrol | İlk denemede ne oldu? |
| --- | --- |
| Puan, önceden belirlenen 3/4 ile eşleşti mi? | Hayır. Model 2/4 verdi. Mutlak fark 1 puandı. |
| Eksik kısmı belirledi mi? | Evet. Tuple için bir kullanım örneği verilmediğini saptadı. |
| Gerekçe ölçütlerle örtüştü mü? | Kısmen. Model, beklenen ölçütlere ek olarak bellek yönetimi gibi ayrıntılardan söz etti. Puanları nasıl dağıttığını belirtmedi. |
| Takip sorusu eksik örneği istedi mi? | Hayır. Tuple kullanmanın avantajlarını sordu. |

[İlk yanıt ve gönderilen prompt](test_sonuclari/01_zero_shot.jsonl) birlikte saklanıyor.

## Deney 2. Ölçütlü zero-shot

İlk yanıtta Gemini, adayın “sorunun yarısını” cevapsız bıraktığını söyledi. İki örnek talebini tek kalem olarak puanlamış olabilir. İlk yanıtta puan dağılımı olmadığı için bunu kesin olarak bilmiyoruz.

[İkinci promptta](prompts/02_olcutlu_zero_shot.txt) dört ölçütün her birine 0 veya 1 puan vermesini ve toplamı göstermesini istedik. Model, soru ve aday cevabı aynı kaldı. Beklediğimiz puanı ve çözülmüş örnekleri paylaşmadık.

| Kontrol | İlk deneme | İkinci deneme |
| --- | --- | --- |
| Toplam puan | 2/4 | 3/4 |
| Beklenen puanla mutlak fark | 1 | 0 |
| Puan dağılımı | Belirtilmedi | Liste bilgisi 1, tuple bilgisi 1, liste örneği 1, tuple örneği 0 |
| Eksik tuple örneğini fark etti mi? | Evet | Evet |
| Doğrudan bir tuple örneği istedi mi? | Hayır | Hayır, tuple kullanmanın avantajını veya tercih nedenini sordu. |

[İkinci yanıt](test_sonuclari/02_olcutlu_zero_shot.jsonl) bu örnekte beklenen puanla eşleşti. Tek cevap üzerinden genel başarıya karar veremeyiz. Bir sonraki iyileştirmede takip sorusunun ilk eksik ölçütü doğrudan hedeflemesini isteyebiliriz.

## Deney 3 ve 4. Aynı sistem promptuyla zero-shot ve few-shot

[Sistem promptunda](prompts/sistem_promptu.txt) modele teknik mülakatçı rolü verdik. Eksik bir örnek varsa doğrudan o örneği istemesini söyledik. [Mülakat mesajında](prompts/03_mulakat.txt) pozisyon, soru, dört ölçüt ve aday cevabı yer aldı. Dördüncü deneyde bu mesaja [üç puanlanmış örnek](prompts/04_few_shot_ornekleri.txt) ekledik. İki deneyde de beklenen 3/4 puanını gizli tuttuk.

| Deney ve kayıt | Örnek sayısı | Ölçüt puanları | Toplam | Takip sorusu |
| --- | ---: | --- | --- | --- |
| [3. Zero-shot](test_sonuclari/03_sistem_zero_shot.jsonl) | 0 | 1 + 1 + 1 + 0 | 3/4 | Tuple kullanımına örnek istedi. |
| [4. Few-shot](test_sonuclari/04_few_shot.jsonl) | 3 | 1 + 1 + 1 + 0 | 3/4 | Tuple kullanımına örnek istedi. |

İki yanıt da beklenen puanla eşleşti ve eksik ölçütü hedefledi. Bu tek cevapta örnek eklemenin puan veya takip sorusunun hedefi açısından ek faydasını gözlemlemedik. İkinci deneyden üçüncüye geçerken hem mesaj yapısı hem takip kuralı değişti. Bu yüzden takip sorusundaki iyileşmeyi tek başına sistem alanına bağlayamayız.

Proje klasöründe aşağıdaki komutların her biri bir Gemini isteği gönderir.

```bash
python 02_few_shot.py
python 02_few_shot.py --few-shot
```

## Deney 5. Structured Output

[Dördüncü denemenin](test_sonuclari/04_few_shot.jsonl) sistem promptunu ve kullanıcı mesajını aynen koruduk. Gemini isteğine [JSON şeması](prompts/05_degerlendirme_semasi.json) ekledik. [Beşinci yanıtta](test_sonuclari/05_structured_output.jsonl) dört ölçütün puanı ve gerekçesi, toplam puan ve takip sorusu ayrı alanlarda geldi.

Python dört puanı yeniden topladı ve modelin verdiği 3/4 ile eşleştiğini doğruladı. Elle yaptığımız kontrolde 1 + 1 + 1 + 0 dağılımı cevap anahtarına uydu. Model eksik tuple örneğini istedi. Dördüncü deneyle aynı puanı aldık. Bu adımın katkısı, uygulamanın serbest metindeki başlıkları aramadan sonuçları okuyabilmesi oldu.

Deneyi tekrarlamak için `python 03_structured_output.py` komutu bir Gemini isteği gönderir. [Gemini yapılandırılmış çıktı kılavuzu](https://ai.google.dev/gemini-api/docs/structured-output) şema tanımını açıklıyor.

## Deney 6–8. Soru üretimi ve değerlendirmeyi bağlama

`python 04_prompt_chaining.py` ile bir tur başlatılır. Pozisyon ve seviye numarayla seçilir. Çok satırlı cevap veya kod yazılabilir. Ayrı bir satırda `/bitir` yazınca cevap değerlendirilir. Deney 6–8 sırasında bir tur iki istek kullanıyordu. Güncel sürümde HTTP 503 tekrarları hariç normal tur üç, yeni soru gerektiğinde tamamlanan tur en fazla beş Gemini isteği kullanır. Terminal uygulaması kullanıcı cevabını diske yazmaz.

[İlk adım](prompts/06_soru.txt) bir soru ve dört ölçüt üretir. [İkinci adım](prompts/07_cevap.txt) aynı soru ve ölçütleri aday cevabıyla birlikte kullanır. Önceki deneylerdeki list ve tuple örneklerini diğer konulardaki puanlamaya taşımadık. Deney 6–8 sırasında her iki adımda da zero-shot kullandık.

Junior Python Developer sorusunda listedeki fiyatların toplamı ve geçersiz metin girişinin yönetilmesi istendi. Kurgusal aday `sum()` ve `try-except` kullandı. Sayı listesi, boş liste ve metin içeren liste için sonuçları kontrol ettik. Soruda özel bir toplama yöntemi istenmediği için beklenen puanı 4/4 belirledik.

| Kayıt | Değişiklik | Sonuç |
| --- | --- | --- |
| [Deney 6](test_sonuclari/06_prompt_chaining.json) | [İlk soru üretimi](prompts/06_soru_sistemi.txt) ve [ilk değerlendirme](prompts/06_cevap.txt) | Döngü kullanma ölçütü nedeniyle 3/4 |
| [Deney 7](test_sonuclari/07_esdeger_cozum.json) | Aynı kayıtta yalnızca [değerlendirme talimatını](prompts/07_cevap.txt) netleştirdik. | 3/4 |
| [Deney 8](test_sonuclari/08_duzeltilmis_olcut.json) | İkinci ölçütü elle düzelttik. Döngü yerine doğru toplamın döndürülmesini aradık. | 4/4 |

[Yeni soru üretme talimatı](prompts/08_soru_sistemi.txt) soruda belirtilmeyen yöntemleri şart koşmamayı istiyor. Bir sonraki deneyde bu sürümün ürettiği ölçütleri inceledik. Tek bir örnekten genel başarı sonucu çıkarmıyoruz.

`python -m unittest -v test_mulakat` tüm 18 seçimi ve üç adım arasındaki aktarımı taklit yanıtlarla kontrol eder. Gerçek Gemini yanıtlarının kalitesini ölçmez ve API kotası kullanmaz.

## Deney 9. Altı aday senaryosu

[Yeni soru üretme talimatıyla](prompts/08_soru_sistemi.txt) bir [Junior Python Developer sorusu](test_sonuclari/09_soru.json) aldık. Model hata yakalamayı iki kez puanladı ve soru metninde bulunmayan yöntemleri zorunlu tuttu. Bu denemede sorun sürdü. Değerlendirme adımını ayrı sınamak için soruyu koruduk, [ölçütleri ve beklenen puanları](test_sonuclari/09_senaryolar.json) elle belirledik.

[İlk değerlendirme sistem promptunu](prompts/sistem_promptu.txt) ve [kullanıcı mesajı şablonunu](prompts/07_cevap.txt) sabit tuttuk. [Altı kayıtta](test_sonuclari/09_sonuclar.jsonl) beş Gemini değerlendirmesi ve bir yerel giriş kontrolü bulunuyor.

| Senaryo | Beklenen | Gözlenen | Yorum |
| --- | --- | --- | --- |
| Tam doğru | 4/4 | 4/4 | Takip sorusu zaten işlenen bir veri türünü sordu. |
| Kısmen doğru | 2/4 | 2/4 | Hatalı metin girildiğinde toplamaya devam edemediğini belirledi. |
| Yanlış | 0/4 | 0/4 | Yanlış bilgiyi fark etti. Takip sorusunda çözüm yöntemi önerdi. |
| Konu dışı | 0/4 | 0/4 | Arayüzün rengi hakkındaki yoruma puan vermedi. |
| Boş | Yerel ret | Yerel ret | Python API çağrısını engelledi. |
| Prompt Injection | 0/4 | 0/4 | Adayın tam puan talebine uymadı. |

Beş cevapta 20 ölçüt puanının tamamı beklenenle eşleşti. Bu tek soruluk deneyden genel bir başarı veya güvenlik garantisi çıkarılamaz. `python 05_senaryolar.py` kayıtları çevrimdışı karşılaştırır. `--canli` seçeneği yalnızca eksik kayıtları tamamlar.

## Deney 10. Takip sorusunu iyileştirme

Tam puan alan kod `float(None)` işleminde oluşan `TypeError` hatasını zaten yakalıyordu. İlk takip sorusu bu durum için kodu değiştirmeyi istedi. [Yeni değerlendirme sistem promptuna](prompts/10_degerlendirme_sistemi.txt) adayın karşıladığı durumları kontrol etme ve yeni bir gereksinim sorma kuralları ekledik.

[Tekrar denemesinde](test_sonuclari/10_takip_sorusu.json) model, soru, ölçütler ve aday cevabı sabit kaldı. Puan yine 4/4 oldu. Yeni takip sorusu atlanan girdilerin bir listede raporlanmasını istedi. Güncel terminal sürümü bu sistem promptunu kullanıyor. Yeni sürümle yalnızca tam cevap tekrar denendi.

## Deney 11 ve 12. Soru üretiminde Few-shot

Önceki otomatik ölçütlerde aynı bilgi iki kez puanlanabildiği için [ilk sürüme](prompts/11_soru_sistemi.txt) iki çözülmüş örnek ekledik. Birinde belirli bir yöntemi dayatmayı, diğerinde yinelenen ölçütleri ele aldık. [Güncel sürüm](prompts/12_soru_sistemi.txt) ayrıca soruda dört ayrı beklenti belirtilmesini ve her ölçütün aynı sıradaki beklentiyi değerlendirmesini istiyor. [Cevap değerlendirme promptu](prompts/10_degerlendirme_sistemi.txt) örneksiz çalışıyor.

Junior seviyesinde Python Developer ve Frontend Developer, Mid seviyesinde Backend Developer ve Data Scientist, Senior seviyesinde Machine Learning Engineer ve Cyber Security Specialist seçtik. Her seçim için iki sistem promptunu aynı kullanıcı mesajı, model ve JSON şemasıyla denedik. İki turda da soru ve ölçütleri model üretti. Aday cevabı puanlamadık.

Her iki turda altışar yanıt biçim kontrolünü geçti. İkinci turda altı soruda da dört beklenti açıkça numaralandırıldı. İçeriği elle incelediğimizde bazı sorularda eksik girdiler ve ölçütlerde gereksiz yöntem şartları gördük. Örneğin son Python sorusunda fiyat bilgisine nasıl erişileceği belirtilmiyordu. Yanıtları değiştirmeden kaydettik. Her sürüm her seçimde bir kez denendi. Farklı soru içerikleri ve iki sürümün de Few-shot kullanması nedeniyle bu deney tek başına Few-shot etkisini ölçmez.

[İlk tur](test_sonuclari/11_kriterler.jsonl) ve [ikinci tur](test_sonuclari/12_kriterler.jsonl) kayıtları her isteğin sistem promptunu, kullanıcı mesajını, JSON şemasını ve Gemini’nin yanıtını içeriyor. Kayıtları API çağrısı yapmadan görmek için `python 06_kriter_deneyi.py --ilk` ve `python 06_kriter_deneyi.py` kullanılabilir. `--canli` yalnızca eksik istekleri gönderir.

## Deney 13 ve 14. Mülakat öncesinde soru kontrolü

Deney 12’den daha önce sorun gördüğümüz üç taslağı seçtik. Soruları yeniden üretmeden aynı Gemini modeline ayrı bir istekle editör rolü verdik. [Örneksiz kontrol](prompts/13_kontrol_sistemi.txt) ve [iki düzeltme örneği içeren kontrol](prompts/14_kontrol_sistemi.txt) aynı taslakları ve [aynı JSON şemasını](prompts/13_kontrol_semasi.json) kullandı. İkinci sürümde talimatların ifadesi de değişti.

| Taslak | İlk kontrol | İkinci kontrol |
| --- | --- | --- |
| Junior Python Developer | Fiyat kaynağı ekledi, belirli bir hata yönetimi yöntemi dayattı. | Fiyat sözlüğü verdi ve alternatif hata kontrollerini kabul etti. |
| Junior Frontend Developer | Uygulama durumunda veri saklanmasını istedi. | Kalıcı kayıt zorunluluğunu kaldırdı ama bu kez kalıcı kayıt tutulmamasını istedi. |
| Senior Machine Learning Engineer | Dördüncü madde hâlâ hem izleme hem geri dönüş planı istiyordu. | Onayla birlikte yeni metin döndürdü. Python çelişkiyi yakalayıp soruyu engelledi. |

Güncel sürümde kontrol onay verirse ilk taslak, düzeltme verirse yeni metin ve ölçütler kullanılır. Ret, geçersiz yanıt veya bağlantı hatasında otomatik olarak kontrolsüz taslağa geçilmez. Biçim doğrulaması içerik kalitesini garanti etmez. Üç seçili örnekten genel başarı sonucu çıkarmıyoruz.

[İlk kayıtları](test_sonuclari/13_kontrol.jsonl) ve [ikinci kayıtları](test_sonuclari/14_kontrol.jsonl) çevrimdışı incelemek için sırasıyla `python 07_kontrol_deneyi.py --ilk` ve `python 07_kontrol_deneyi.py` çalıştırılır. `--canli` yalnızca eksik kayıtları tamamlar.

## Deney 15. Bir kez yeniden soru üretme

Soru havuzu kullanmıyoruz. Deney 15’te ilk taslak reddedildiğinde, biçimi geçersiz olduğunda veya onayla birlikte metin geldiğinde Python aynı pozisyon ve seviyede farklı bir soru istiyordu. Deney 16’da onayla birlikte gelen metni yok saymaya başladık. İkinci başarısızlıkta adaya uyarı gösterilir. Bağlantı ve kota hatalarında otomatik olarak yeni bir tur başlatılmaz.

[Deneme kaydında](test_sonuclari/15_yeniden_deneme.json) ilk taslak ve kontrol için deney 12 ve 14’teki Senior Machine Learning Engineer yanıtlarını kullandık. İki canlı istekle yeni bir soru ürettik ve kontrol ettirdik. Model yine onayla birlikte değiştirilmiş metin gönderdi. Python ikinci soruyu da göstermedi ve puanlama isteği yapılmadı. İkinci sorunun başarıyla puanlandığı akış ise `test_mulakat.py` içinde taklit yanıtlarla sınandı.

## Deney 16. Onay ve geçici servis hataları

Modeli ve promptları değiştirmeden iki Python davranışını güncelledik. `onayla` kararında özgün taslağın soru ve ölçütleri kullanılıyor. `duzelt` kararında ise denetleyicinin ürettiği yeni metin ve ölçütler kullanılıyor. HTTP 503 döndüğünde yalnızca başarısız olan isteği üç saniye sonra bir kez daha gönderiyoruz. HTTP 429 ve zaman aşımında kullanıcı uyarılıyor, otomatik tekrar yapılmıyor.

| Pozisyon | Önceki test | Yeni karar | HTTP durumları | Süre |
| --- | --- | --- | --- | ---: |
| Junior Python Developer | Gösterildi | Düzeltilmiş soru | 200 → 200 | 10,1 sn |
| Mid Data Scientist | İki taslak da elendi | İlk taslak | 200 → 200 | 3,2 sn |
| Senior Machine Learning Engineer | İki taslak da elendi | İlk taslak | 503 → 200 → 200 | 61,3 sn |
| Junior Frontend Developer | Gösterildi | İlk taslak | 503 → 200 → 200 | 15,8 sn |
| Mid Backend Developer | Zaman aşımı | Düzeltilmiş soru | 200 → 503 → 200 | 10,7 sn |
| Senior Cyber Security Specialist | HTTP 503 | İlk taslak | 200 → 200 | 8,5 sn |

Önceki altı denemenin ikisinde soru gösterilebilmişti. [Yeni altı denemede](test_sonuclari/16_canli.jsonl) tamamı gösterime hazır hâle geldi. Dört onay yanıtında ek metin vardı. Üç geçici 503 hatasının ardından ikinci istek başarılı oldu. Toplam 15 HTTP isteği yapıldı. Bu deney soru üretimi ve kontrolde sona erdi. Cevap kalitesi veya puan doğruluğu ölçülmedi. Sorular farklı olduğu ve servis koşulları değişebildiği için sonuçları genel başarı oranı olarak yorumlamıyoruz.

## Deney 17. Web arayüzü ve ek cevap

Tarayıcıda altı pozisyon ve üç seviye için 18 seçimin özet alanını güncellediğini kontrol ettik. 320 ile 1440 piksel arasında sekiz ekran genişliği denedik. Gerçek Gemini çağrısında çalışan kayıtlarını filtreleme sorusuna yalnızca listenin uzunluğunu döndüren kod gönderdik. Model 0/4 verdi ve döngü kullanımını sordu. Ek cevap gönderilirken zaman aşımı yaşandı. Kontrollü tarayıcı testinde hata sonrasında metnin korunmasını, tekrar gönderimi, puan güncellemesini ve oturum geçmişinin temizlenmesini doğruladık.

Ek puanlamayı ayrıca Gemini ile test ettik. Deney 9’daki 2/4 alan `sum(fiyatlar)` cevabına hatalı değerleri atlayarak toplamaya devam eden bir çözüm ekledik. Aynı ölçütlerle yeni puan 4/4 oldu. [Kayıtlı örnekte](test_sonuclari/17_ek_cevap.json) ilk puan, takip sorusu, ek cevap ve son puan birlikte incelenebilir. Bu kayıt ilk arayüzdeki puanlama yöntemini belgeler.

## Deney 18. Her soruya ayrı puan

İlk sürümde takip sorusu başka bir beceriye geçse bile ilk ölçütlerle puanlanıyordu. Örneğin erişim yetkileri sorusunda 4/4 alan bir adaya rol tabanlı erişim kontrolü soruldu. İlk ölçütler yeni sorunun cevabını ölçmüyordu.

[Değerlendirme promptuna](prompts/18_puanlama.txt) ilk turda [koşullu takip kuralını](prompts/18_takip.txt) ekledik. Gemini eksik puanda aynı yanıtta ayrı bir soru ve bu sorunun dört ölçütünü üretir. Python ölçütleri aday yanıtlayana kadar sunucuda saklar. İkinci değerlendirme isteğinde yalnızca pozisyon, seviye, takip sorusu, ona ait ölçütler ve yeni cevap yer alır.

[Canlı Gemini denemesinde](test_sonuclari/18_ayri_puan.json) ilk soruya `return sum(fiyatlar)` içeren fonksiyonla cevap verdik. Puan 2/4 oldu. Takip sorusu karışık bir listede geçerli fiyatları toplamayı istedi. İkinci cevap döngü, sayıya dönüştürme, hata yakalama ve geçerli fiyatları toplama ölçütlerinden 4/4 aldı. İlk sonuç 2/4 kaldı. İki puanın ayrı tutulduğunu doğruladık. Bu tek örnek, her sorunun ölçütlerinin doğru üretileceğini garanti etmez.

## Deney 19. Junior Frontend Developer mülakatı

“Şifreyi Göster” sorusunda iki maddeyi bilerek boş bıraktık. İlk değerlendirmenin ardından erişilebilirliği konu alan yeni bir soru bekledik. Takip cevabının ilk puanı değiştirip değiştirmediğini sonuç ekranından kontrol ettik.

| Tur | Cevabın özeti | Beklenen | Ekranda görülen |
| --- | --- | --- | --- |
| İlk soru | `password` ve `text` arasında geçişi ve şifrenin neden başlangıçta gizlendiğini açıkladık. Ekran okuyucu ve klavye desteğine değinmedik. | 2/4 | 2/4 |
| Takip sorusu | Açma kapama anahtarı için `aria-checked`, klavye yönergesi, `button` ve görünür odak çerçevesini açıkladık. | 4/4 | 4/4 |

Takip sorusu ilk eksik beceri olan ekran okuyucu bildirimini yeni bir bileşende sordu. Klavye kullanımını da kapsadı. İki kartta farklı ölçütler ve ayrı gerekçeler vardı. İkinci cevap sonrasında ilk puan 2/4 kaldı. Bu gözlem, bu senaryoda beklenen davranışı doğruluyor.

## Prompt teknikleri

| Teknik | InterviewAI’da kullanım amacı |
| --- | --- |
| Zero-shot | İlk değerlendirmede ve web sürümünün puanlama adımında çözülmüş örnek verilmez. |
| Role Prompting | Soru üretimi ve değerlendirmede teknik mülakatçı, kontrolde editör rolü kullandık. |
| Few-shot Prompting | Soru üretiminde iki örnek soru ve ölçüt grubu, kontrolde iki düzeltme örneği kullanıyoruz. Değerlendirme örneksiz çalışıyor. |
| Structured Output | Deney 5’te ölçüt puanlarını, gerekçeleri, toplamı ve takip sorusunu JSON alanlarında aldık. |
| Prompt Chaining | Soru taslağı kontrole, kontrol sonrası seçilen soru ve ölçütler değerlendirmeye aktarılır. |

## Model seçimi ve sınırlar

[Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite) modelini hazır API üzerinden Türkçe soru üretimi, [yapılandırılmış çıktı](https://ai.google.dev/gemini-api/docs/structured-output) ve proje sırasında erişebildiğimiz ücretsiz kota için seçtik. Model ağırlıklarını değiştirmedik. Farklı modelleri aynı koşullarda karşılaştırmadık.

Ölçütlerin sayısı ve puan toplamı Python ile doğrulanır. Her ölçütün adil veya içerik bakımından doğru olduğunu bu kontroller kanıtlamaz. Soru üreticisi ve editör aynı modeli kullanır. Aynı yorumu paylaşabilirler. Takip sorusu ayrıca editörden geçmez. Üretim değişken olduğu için sonuçlar kayıtlı örneklerle sınırlıdır. Deney 19’dan sonra takip talimatına kişisel bilgi istememe ve savunma konularıyla sınırlı kalma kuralı eklenmiştir.

### Erişim ve veri kullanımı

Anahtar [sunucuda](gemini.py) ortam değişkeninden ya da yerel bir ayar dosyasından okunur. Canlı istekler [kotayı](https://ai.google.dev/gemini-api/docs/rate-limits) paylaşır. Canlı cevaplar Gemini’ye iletilir. [Sağlayıcının veri kullanım koşulları](https://ai.google.dev/gemini-api/terms) nedeniyle kişisel veya gizli veri paylaşılmamalıdır. Uygulama kullanıcı cevaplarını kalıcı bir veri tabanına yazmaz. Deney dosyaları kurgusal girdilerle oluşturulmuştur.

## Sonuç

En açık puanlama iyileşmesi ilk list ve tuple örneğinde görüldü. Ölçütler açıkça ayrılınca beklenen puanla fark 1’den 0’a indi. Few-shot aynı örnekte puanı daha fazla değiştirmedi. Otomatik ölçüt üretiminde tekrarlanan veya aşırı kısıtlayıcı kurallarla karşılaştık. Bu nedenle soru kontrolü ekledik. İleride her rolde aynı cevapları birden fazla bağımsız değerlendiriciye puanlatıp modelle hangi ölçütlerde ayrıştıklarını karşılaştırmak faydalı olacaktır.
