# FikirRadar

FikirRadar, girişim fikirlerini yalnızca puanlamak yerine onları açıklanabilir, kaynaklı ve uygulanabilir bir doğrulama planına dönüştüren yerel bir karar destek uygulamasıdır.

![FikirRadar arayüzü](assets/presentation/fikirradar-product-mockup.png)

> FikirRadar üretken bir bulut dil modeli kullanmaz. Yapay zekâ destekli karar katmanı; TF-IDF, kosinüs benzerliği ve açıklanabilir belirlenimci kurallarla tamamen yerel olarak çalışır.

## İki dakikalık anlatım metni

Bu projede **FikirRadar** adını verdiğim bir girişim fikri analiz uygulaması geliştirdim. Bu projeyi yaparken temel amacım, insanların akıllarındaki bir fikrin yalnızca “iyi” veya “kötü” olarak değerlendirilmesi yerine; hangi yönlerinin güçlü, hangi varsayımlarının riskli ve ilk olarak neyin test edilmesi gerektiğini görebilmesini sağlamaktı.

Kullanıcı uygulamaya girişim fikrini, hedef müşterisini, çözmek istediği problemi ve mevcut alternatifleri giriyor. FikirRadar bu bilgileri beş ölçütte değerlendiriyor. Ardından belgelerdeki kelime ağırlıklarına göre en ilgili bölümleri buluyor. Bunun için TF-IDF ve kosinüs benzerliği yöntemlerini kullanıyor, yararlandığı kaynakları gösteriyor ve fikre özel bir doğrulama raporu hazırlıyor.

Uygulamada yedi farklı yapay zekâ destekli karar aracı bulunuyor. Bu araçlar fikri netleştirme, MVP kapsamı oluşturma, deney planlama, riskleri test etme, kanıtları özetleme, müşteri görüşmesi hazırlama ve kısa sunum metni üretme görevlerini yerine getiriyor. Kullanıcı isterse bütün araçları tek düğmeyle çalıştırabiliyor ve sonuçları Markdown veya JSON olarak indirebiliyor.

Bu projeyi geliştirirken öğrendiğim en önemli şey, yapay zekânın yalnızca bir sonuç üretmesinin yeterli olmadığıdır. Kullanıcı sonucun neden üretildiğini, hangi kaynağa dayandığını ve bundan sonra hangi adımı atması gerektiğini de görmelidir. Ayrıca iyi bir MVP’nin çok fazla özellik içeren bir ürün değil, en riskli varsayımı hızlı ve ölçülebilir biçimde test eden en küçük çözüm olduğunu öğrendim.

Sonuç olarak tamamen yerel çalışan, API anahtarı gerektirmeyen, yedi yapay zekâ destekli karar aracı bulunan ve 102 otomatik testin tamamından geçen işlevsel bir MVP ortaya çıkardım.

---

## Ayrıntılı proje açıklaması

## Projeyi neden yaptım?

Yeni bir girişim fikri oluşturmak kolaydır; ancak bu fikrin gerçekten bir probleme dayanıp dayanmadığını anlamak daha zordur.

Birçok fikir şu sorular yanıtlanmadan geliştirilmeye başlanır:

- Hangi kullanıcı grubunun problemi çözülüyor?
- Bu problem gerçekten önemli mi?
- Kullanıcı bugün bu problemi nasıl çözüyor?
- Fikrin en riskli varsayımı nedir?
- İlk sürümde hangi özellikler mutlaka bulunmalıdır?
- Fikir en düşük maliyetle nasıl test edilebilir?

FikirRadar'ı, bu soruları sistematik biçimde yanıtlayan ve kullanıcıya yalnızca analiz değil, uygulanabilir bir sonraki adım sunan bir ürün olarak tasarladım.

## Ne yapmaya çalıştım?

Bu projede dört temel hedefim vardı:

1. **Fikri anlaşılır hâle getirmek:** Kullanıcının dağınık düşüncelerini açık bir problem, müşteri ve değer önerisine dönüştürmek.
2. **Riskleri görünür yapmak:** Fikrin en zayıf yönünü ve doğrulanması gereken varsayımlarını göstermek.
3. **Analizi eyleme dönüştürmek:** Kullanıcıya MVP kapsamı, müşteri görüşmesi, deney planı ve 48 saatlik ilk adım vermek.
4. **Güvenilir bir sistem kurmak:** Kaynak yoksa bilgi uydurmayan, gerekçelerini gösteren ve kullanıcı verilerini dışarı göndermeyen yerel bir yapı oluşturmak.

## Ortaya çıkan ürün

FikirRadar'ın tamamlanan sürümünde:

- Beş ölçütlü açıklanabilir fikir analizi
- Yedi işlevsel yapay zekâ destekli karar aracı
- Yedi aracın tüm çıktılarını tek işlemde hazırlayan toplu paket
- Kaynaklı belge arama ve kanıt gösterimi
- MVP kapsamı ve teknik uygulama planı
- Müşteri görüşmesi ve deney önerileri
- Dört haftalık pilot yol haritası
- Markdown ve JSON dışa aktarma
- Masaüstü ve mobil uyumlu arayüz
- 102/102 başarılı otomatik test

bulunmaktadır.

Uygulama tamamen yerel çalışır. Ücretli API, API anahtarı, bulut tabanlı büyük dil modeli veya sürekli internet bağlantısı gerektirmez.

## Uygulama nasıl çalışıyor?

### 1. Kullanıcı fikrini tanımlar

Kullanıcı aşağıdaki alanları doldurur:

- Girişim fikri
- Hedef müşteri
- Çözülmek istenen problem
- Kullanılan mevcut alternatifler

Form alanları doğrulanır ve aşırı uzun ya da eksik girişler güvenli biçimde engellenir.

### 2. Yerel belgeler aranır

Girilen bilgiler tek bir arama sorgusuna dönüştürülür. Sistem:

- Belgeleri küçük ve örtüşmeli parçalara ayırır.
- TF-IDF ile metinleri sayısal olarak temsil eder.
- Kosinüs benzerliğiyle en ilgili beş parçayı bulur.
- Gerçek kaynak adını, varsa PDF sayfa numarasını ve benzerlik oranını korur.

Yeterli kaynak bulunamazsa sistem bunu açıkça belirtir; kaynak veya kanıt uydurmaz.

### 3. Fikir beş ölçütte değerlendirilir

FikirRadar aşağıdaki ölçütleri kullanır:

1. Problem netliği
2. Hedef kitle netliği
3. Uygulanabilirlik
4. Farklılaşma potansiyeli
5. Doğrulanabilirlik

Her puan açıklanabilir kurallarla hesaplanır. Kullanıcı yalnızca sonucu değil, puanın nedenini de görebilir.

### 4. Riskler ve sonraki adım belirlenir

Sistem:

- En zayıf ölçütü belirler.
- Kritik varsayımları listeler.
- 48 saat içinde uygulanabilecek ilk doğrulama adımını önerir.
- Yedi günlük saha çalışması planı oluşturur.
- Fikrin saha testine ne kadar hazır olduğunu gösterir.

### 5. Yapay zekâ araçları çalıştırılır

Kullanıcı araçları tek tek veya toplu biçimde çalıştırabilir.

### 6. Sonuçlar indirilebilir

Hazırlanan çalışma:

- İnsan tarafından okunabilen Markdown raporu
- `2.0` şemasına uygun JSON dosyası
- Seçilen yapay zekâ aracının Markdown çıktısı
- Yedi aracın bütün çıktılarını birleştiren paket

olarak indirilebilir.

## Yedi yapay zekâ destekli karar aracı

### Fikri Keskinleştir

Fikrin hedef müşterisini, problem tanımını ve değer önerisini daha açık hâle getirir.

### MVP Mimarı

İlk sürümde mutlaka bulunması gereken özellikleri, kapsam dışı bırakılacak işleri ve ana başarı ölçütünü belirler.

### Deney Pilotu

Fikrin en önemli varsayımlarını test etmek için düşük maliyetli ve ölçülebilir deneyler hazırlar.

### Risk Stres Testi

Kritik riskleri, başarısızlık sinyallerini ve karar eşiklerini gösterir.

### Kanıt Sentezi

Gerçek belge kaynaklarını, sayfa numaralarını, benzerlik oranlarını ve kısa alıntıları koruyarak kanıt özeti oluşturur.

### Görüşme Tasarımcısı

Kullanıcıyı belirli bir cevaba yönlendirmeyen tarafsız müşteri görüşmesi soruları ve kayıt şablonu hazırlar.

### Pitch Yazarı

Problemi, hedef müşteriyi, çözümü ve farklılaşmayı içeren kısa bir sunum metni üretir.

## Teknik olarak nasıl geliştirdim?

### Kullanılan teknolojiler

- **Python 3.11+:** Uygulamanın ana programlama dili
- **Streamlit:** Kullanıcı arayüzü
- **SQLite:** Yerel belge ve üst veri saklama
- **scikit-learn:** TF-IDF ve kosinüs benzerliği
- **pypdf:** PDF dosyalarından metin çıkarma
- **pandas ve NumPy:** Veri işleme
- **pytest:** Otomatik testler

### Mimari yaklaşım

Uygulamanın arayüz, analiz, belge okuma, veri saklama ve raporlama sorumluluklarını ayrı modüllere böldüm.

```text
Kullanıcı formu
      |
      v
Girdi doğrulama
      |
      +----------------------+
      |                      |
      v                      v
Belge arama             Kural tabanlı analiz
TF-IDF + kosinüs              |
      |                       |
      +-----------+-----------+
                  v
        Yerel yapay zekâ içgörüleri
                  |
                  v
     MVP planı + 7 karar destek aracı
                  |
                  v
       Arayüz + Markdown/JSON raporu
```

Bu yapı sayesinde:

- Her modül bağımsız olarak test edilebildi.
- Arayüz ile analiz kuralları birbirinden ayrıldı.
- İleride isteğe bağlı yerel bir dil modeli eklenebilmesi kolaylaştırıldı.
- Teknik hatalar kullanıcı dostu Türkçe mesajlara dönüştürüldü.

## Ne öğrendim?

### 1. İyi bir MVP, çok özellik demek değildir

Başlangıçta bir ürünü geliştirmek için mümkün olduğunca fazla özellik eklemek gerektiğini düşünüyordum. Bu projede asıl amacın, en riskli varsayımı en kısa sürede test etmek olduğunu öğrendim.

MVP'nin görevi tamamlanmış büyük bir ürün olmak değil; şu soruya cevap vermektir:

> Kullanıcı gerçekten bu probleme ve çözüme ihtiyaç duyuyor mu?

### 2. Yapay zekâ sonucu açıklanabilir olmalıdır

Kullanıcıya yalnızca bir skor göstermek güven oluşturmaz. Skorun neden verildiğini, hangi girdilerin etkili olduğunu ve hangi kaynakların kullanıldığını da göstermek gerekir.

Bu nedenle FikirRadar'da:

- Puan gerekçelerini görünür yaptım.
- Gerçek kaynak adlarını korudum.
- PDF kaynaklarında varsa sayfa numaralarını gösterdim.
- Benzerlik oranlarını sundum.
- Yeterli kaynak yoksa bunu açıkça belirttim.

### 3. Kaynak yoksa bilgi uydurmamak gerekir

Bir yapay zekâ ürününde etkileyici görünen bir cevap üretmekten daha önemli olan şey güvenilir olmaktır. Sistem yeterli kanıt bulamadığında bunu gizlemek yerine kullanıcıya söylemelidir.

Bu yaklaşımın ürün güveni açısından temel bir gereklilik olduğunu öğrendim.

### 4. Kullanıcı arayüzü, teknik sistem kadar önemlidir

Arka planda çalışan analiz güçlü olsa bile kullanıcı ne yapacağını anlamıyorsa ürün tamamlanmış sayılmaz.

Bu nedenle arayüzde:

- Kullanıcının hangi aşamada olduğunu gösterdim.
- Yapay zekâ araçlarını analizden önce görünür yaptım.
- İşlem durumlarını ve 7/7 ilerlemeyi ekledim.
- Sonuçları bölümlere ayırdım.
- Mobil görünümü ayrı olarak düzenledim.

### 5. Testler ürün kalitesinin bir parçasıdır

Testleri yalnızca hataları bulmak için değil, geliştirilen özelliklerin gerçekten birlikte çalıştığını doğrulamak için kullandım.

102 otomatik test:

- Form doğrulamasını
- Belge yüklemeyi
- TF-IDF aramasını
- Beş ölçütlü puanlamayı
- Yedi yapay zekâ aracını
- Tam yapay zekâ paketini
- Markdown ve JSON dışa aktarmayı
- Güvenlik sınırlarını
- Hatalı ve eksik veri durumlarını

kontrol etmektedir.

### 6. Yerel mimarinin avantajlarını ve sınırlarını öğrendim

Yerel çalışma:

- Kullanıcı verilerinin cihazdan çıkmamasını sağlar.
- API maliyetini ortadan kaldırır.
- İnternet olmadan çalışabilir.
- Sonuçları daha denetlenebilir hâle getirir.

Bunun karşılığında TF-IDF tabanlı arama, anlamsal gömme modelleri veya büyük dil modelleri kadar esnek değildir. Bu nedenle sistemin sınırlarını açıkça belirtmenin önemli olduğunu öğrendim.

## Geliştirme sırasında çözdüğüm temel problemler

### Sorun: Analiz yalnızca puan veriyordu

**Çözüm:** Puanın yanına gerekçe, risk, deney, müşteri görüşmesi ve ilk adım ekledim.

### Sorun: Yapay zekâ özellikleri yeterince görünür değildi

**Çözüm:** Yedi araçlık yetenek matrisi, ayrı eylem düğmeleri ve 7/7 toplu çalışma akışı oluşturdum.

### Sorun: Kaynaklar ile sonuç arasındaki ilişki belirsizdi

**Çözüm:** Kaynak adı, varsa PDF sayfası, benzerlik oranı ve kısa alıntı içeren kanıt kartları ekledim.

### Sorun: Uygulama teknik bir prototip gibi görünüyordu

**Çözüm:** Ürün kontrol merkezi, skor radarı, durum konsolu, kart tabanlı düzen ve mobil uyumlu tasarım geliştirdim.

### Sorun: Özelliklerin birlikte çalıştığı kesin değildi

**Çözüm:** Ana akışları, sınır durumlarını, yapay zekâ araçlarını ve raporları kapsayan 102 otomatik test hazırladım.

## Projenin sonucu

Bu proje sonunda:

- Çalışan bir girişim fikri analiz uygulaması
- Kaynaklarını gösterebilen yerel belge arama sistemi
- Yedi işlevsel yapay zekâ aracı
- Uygulanabilir MVP ve doğrulama planı
- Modern ve mobil uyumlu arayüz
- İndirilebilir proje çıktıları
- Testlerle doğrulanmış yerel bir MVP

ortaya çıktı.

Projenin en önemli farkı, kullanıcıya yalnızca “fikrin iyi” veya “fikrin kötü” dememesi; fikrin neden bu durumda olduğunu ve kullanıcının bundan sonra ne yapması gerektiğini göstermesidir.

## Kurulum

Proje klasörüne geçin:

```bash
cd fikirradar
```

Sanal ortam oluşturun:

```bash
python -m venv .venv
```

Windows üzerinde sanal ortamı etkinleştirin:

```powershell
.venv\Scripts\activate
```

macOS veya Linux üzerinde:

```bash
source .venv/bin/activate
```

Bağımlılıkları yükleyin:

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
streamlit run app.py
```

Tarayıcı otomatik açılmazsa:

```text
http://127.0.0.1:8501
```

adresini açın.

İlk çalıştırmada `data/fikirradar.db` otomatik olarak oluşturulur ve `documents` klasöründeki belgeler dizine eklenir.

## Testleri çalıştırma

```bash
pytest -v
```

Beklenen sonuç:

```text
102 passed
```

## Yeni belge ekleme

1. `.txt`, `.md` veya metin katmanına sahip `.pdf` dosyasını `documents/` klasörüne kopyalayın.
2. Uygulamanın kenar çubuğundaki **Belgeleri Yeniden İndeksle** düğmesine basın.
3. Belge ve parça sayaçlarının güncellendiğini kontrol edin.

Uygulamada OCR desteği yoktur. Metin katmanı olmayan taranmış PDF dosyaları uyarıyla atlanır.

## Temel klasör yapısı

```text
fikirradar/
├── app.py                  # Streamlit uygulaması
├── requirements.txt       # Python bağımlılıkları
├── README.md               # Ayrıntılı proje belgesi
├── README_TR.md            # Anlatım odaklı Türkçe proje belgesi
├── QA_REPORT.md            # Test ve kalite raporu
├── documents/              # Yerel kaynak belgeleri
├── data/                   # SQLite veritabanı
├── src/
│   ├── ai_copilot.py       # Yedi yapay zekâ aracı
│   ├── ai_insights.py      # Yerel içgörü motoru
│   ├── analyzer.py         # Analiz akışı
│   ├── database.py         # SQLite işlemleri
│   ├── document_loader.py  # TXT, MD ve PDF okuma
│   ├── retriever.py        # TF-IDF belge arama
│   ├── scoring.py          # Beş ölçütlü puanlama
│   ├── report_exporter.py  # Markdown ve JSON çıktıları
│   └── ui.py               # Arayüz ve tasarım sistemi
└── tests/                  # Otomatik testler
```

## Sınırlılıklar

- Sistem üretken bir bulut dil modeli kullanmaz.
- TF-IDF sözcük eşleşmesine dayanır; eş anlamlı ifadeleri her zaman yakalayamaz.
- PDF desteği yalnızca metin katmanı bulunan belgeler içindir.
- Üretilen skorlar yatırım tavsiyesi veya başarı tahmini değildir.
- Gerçek müşteri görüşmelerinin ve saha testlerinin yerini tutmaz.
- SQLite ve bellekte tutulan TF-IDF dizini küçük ve orta büyüklükteki belge koleksiyonları için tasarlanmıştır.

## Gelecekte yapılabilecek geliştirmeler

- İsteğe bağlı yerel büyük dil modeli desteği
- Türkçe anlamsal gömme modeli
- OCR ile taranmış PDF desteği
- Birden fazla fikri karşılaştırma
- Deney sonuçlarını zaman içinde izleme
- Ekip kullanımı için kimlik doğrulama ve rol yönetimi

Bu geliştirmeler yapılırken uygulamanın çevrimdışı, gizlilik odaklı ve API anahtarsız çalışma yaklaşımı korunmalıdır.

## Etik ve gizlilik

FikirRadar'ın ürettiği puanlar ve öneriler kesin yatırım veya başarı tahmini değildir. Sonuçlar; kullanıcı girdileri, yerel girişimcilik belgeleri ve açıklanabilir kurallar kullanılarak oluşturulur.

Uygulama kullanıcı girdilerini kalıcı olarak saklamaz ve cihaz dışına göndermez. `documents` klasörüne yalnızca gerekli ve paylaşılmasına izin verilen içerikler eklenmelidir.
