# 🌿 OptiRoute AI: Yeşil Lojistik, Çok Modlu (Multimodal) Karar Destek & Hızlı Rota Platformu
## Teknoloji Transfer Ofisi (TTO) Değerlendirme, Ticarileşme ve Ar-Ge Sunum Dosyası

**Hazırlayan:** OSTİM Teknik Üniversitesi – Lojistik Programı Öğrencisi *(Harvard CS50 AI · 5 Teknik Proje · 1 Patent Başvuru Araştırması · Maker Portföyü)*  
**Kategori:** Akıllı Ulaşım Sistemleri, Yeşil Lojistik (Green Logistics), Karar Destek Yazılımı (DSS)  
**Hedef Destek Programları:** Üniversite TTO Ön Kuluçka / Ticarileşme · TÜBİTAK 2209-A / 2209-B · TEKNOFEST Akıllı Ulaşım · AB Yeşil Mutabakat (CBAM/SKDM) Uyum Çözümleri

---

## 1. Yönetici Özeti: "Buna Neden Gerek Var?" Sorusuna Doğrudan Yanıt

TTO değerlendirmelerinde harita tabanlı projelere sıkça *"Google Maps, Yandex veya OSRM zaten A'dan B'ye rota çiziyor; buna ne gerek var?"* itirazı gelmektedir. **OptiRoute AI bir navigasyon/harita çizim uygulaması değildir; fiziksel lojistik kısıtlarını, ekipman mühendisliğini ve karbon ekonomisini birleştiren bir Çok Kriterli Karar Destek Motorudur.**

Standart harita API'lerinin **çözemediği 5 somut saha problemi**:
1. **Kesintisiz Karayolu Yanılgısı:** Standart araç rotalama (VRP) algoritmaları Ankara'dan Boston'a, Tokyo'ya veya Melbourne'a doğrudan tır rotası çizmeye çalışır. OptiRoute AI, **kıtalararası/ada bariyerini** algılayıp karayolunu tek başına **otomatik reddeder** ve **3 Bacaklı Multimodal Zincir (Ön Taşıma + Deniz/Hava Ana Taşıma + Son Taşıma)** kurar.
2. **Dorse ve Ekipman Körlüğü:** Navigasyon sistemleri dorse tipini bilmez. OptiRoute AI; soğuk zincir yüküne **Frigorifik Dorse**, liman/tren transferine kapalı tenteli tır yerine zorunlu **Konteyner Dorsesi (Şasi)**, ağır sanayiye **Sal Dorse** atar (`equipment_specs.json`).
3. **Navlun Kaybı (Chargeable Weight İhmali):** Yalnızca kg ağırlığına göre araç seçmek hacimli ama hafif yüklerde (ör. 75 m³ tekstil/elektronik) yanlış araç ve yanlış fiyatlama doğurur. Sistem, kara (`1 m³ = 333 kg`), deniz (`1 m³ = 1.000 kg`) ve hava (`1 m³ = 167 kg`) **Ücretlendirilebilir Ağırlık** tahkimini canlı uygular.
4. **AB Yeşil Mutabakat & Sınırda Karbon Vergisi (CBAM/SKDM):** İhracatçı KOBİ'lerin EN 16258 standardına göre ton-km başına CO₂ salımını (`g CO₂ / ton·km`) hesaplayıp modlar arası emisyon/maliyet dengesini görmesi artık yasal/ticari zorunluluktur.
5. **Parçalı Veri Sorunu (Liman + Havalimanı + Karayolu):** Dünya limanları ayrı kaynakta, havalimanları ayrı kaynakta, şehir içi filo optimizasyonu ayrı yazılımdadır. OptiRoute AI **3.662 dünya limanı + küresel kargo havalimanları + şehir içi CVRP** motorunu tek platformda birleştirir.

---

## 2. Sistem Mimarisi ve Teknik Çekirdek

```mermaid
flowchart TB
    U["Kullanıcı Arayüzü (Zümrüt Yeşil Lojistik Kokpiti)\noptiroute_web.html (Sunucusuz) | templates/index.html | hizli_hesapla.html"] --> API["Flask REST API (app.py)"]
    API --> CVRP["Şehir İçi Filo Motoru\n(core/cvrp_optimizer.py)\nClarke-Wright Savings + 2-Opt"]
    API --> MM["3 Bacaklı Multimodal Karar Motoru\n(core/multimodal_optimizer.py)"]
    CVRP --> CHECK["Kesintisiz Karayolu & Ekipman Denetimi\n(OVERSEAS_REJECTED / Frigo Uyumu)"]
    MM --> CW["Chargeable Weight + EN 16258 CO2 Hesabı"]
    API --> DATA["Doğrulanmış Küresel Veri Katmanı\n3.662 NGA Pub.150 Limanı | OurAirports | 53 Küresel Merkez | equipment_specs.json"]
```

### Temel Teknik Bileşenler
- **Backend & API (`app.py`):** Python Flask tabanlı modüler REST servisleri (`/api/optimize`, `/api/multimodal-compare`, `/api/equipment-specs`, `/api/world-points`, `/hizli-hesapla`).
- **Optimizasyon & Arama Algoritmaları (`core/optimizer.py`, `core/cvrp_optimizer.py`):**
  - *Clarke-Wright Savings + CS50 AI 2-Opt Yerel Arama* ile kapasite kısıtlı çoklu araç rotalama (CVRP).
  - Gerçek yol geometrisi için OSRM API istemcisi + kesinti durumunda otomatik **Haversine Fallback** (`core/osrm_client.py`).
- **Çift Çalışma Modu (Sıfır Kurulum + Sunucu Modu):** Hem Python/Flask sunucusu (`baslat.bat`) üzerinden API destekli çalışır, hem de tek dosya olarak açılabilen `optiroute_web.html` ve `hizli_hesapla.html` ile sunucusuz ortamda doğrudan tarayıcıda çalışır.

---

## 3. Kullanılan Doğrulanmış Küresel Veri Setleri (Havalimanı & Denizyolu Verileri)

Proje sadece sentetik "örnek 3-5 nokta" ile değil, uluslararası resmi veri kaynaklarından otomatik ayıklanan gerçek koordinat veri tabanlarıyla çalışmaktadır:

### A) Denizyolu Verisi: NGA Pub. 150 – World Port Index (250 Sayfa PDF → JSON)
- **Kaynak:** ABD Ulusal Jeo-uzamsal İstihbarat Ajansı (**NGA Pub. 150 – World Port Index, 24th Edition**).
- **Veri Mühendisliği:** 250 sayfalık teknik PDF içerisindeki sıkıştırılmış metin akışları (`FlateDecode` / `TJ` operatörleri), harici ücretli/ağır kütüphaneler kullanılmadan tarafımızca yazılan saf Python ayrıştırıcısı (`scripts/extract_wpi_ports.py`) ile okundu; derece-dakika koordinatlar (`DDMMN/S`, `DDDMMW/E`) ondalık enlem/boylama dönüştürülerek **`data/world_ports_pub150.json`** üretildi.
- **Doğrulanmış Envanter:**
  - Toplam **3.662 küresel liman** (`159` Büyük/L, `360` Orta/M, `985` Küçük/S, `2.152` Çok Küçük/V, `6` sınıflandırılmamış/U).
  - **54 Türkiye limanı** (İstanbul, Ambarlı, Mersin, İzmir, Aliağa, Gemlik, Tekirdağ vb.).
  - Canlı arama uç noktası (`/api/world-points?q=...`) ile tüm 3.662 liman arasında anlık sorgulama; sunucusuz `hizli_hesapla.html` içinde ise en kritik 210 Büyük/L ve Türkiye limanı gömülüdür.

### B) Havayolu Verisi: OurAirports (`davidmegginson/ourairports-data`) Entegrasyonu
- **Kaynak:** Açık kaynaklı küresel havacılık veri tabanı **OurAirports (`airports.csv`)**.
- **Veri Mühendisliği:**
  - `data/world_airports.json` içerisinde halihazırda Türkiye ve 6 kıtayı kapsayan **41 ana uluslararası kargo/yolcu havalimanı** (Ankara Esenboğa `ESB`, İstanbul `IST`, Sabiha Gökçen `SAW`, Sydney `SYD`, Melbourne `MEL`, Boston `BOS`, New York `JFK`, Tokyo `NRT`/`HND`, Şanghay `PVG`, Pekin `PEK`, Frankfurt `FRA`, Dubai `DXB`, Sao Paulo `GRU`, Johannesburg `JNB` vb.) hazır olarak yer almaktadır.
  - **`scripts/import_ourairports.py`** aracı ile kullanıcı `ourairports-data` reposundan `airports.csv` dosyasını indirip `data/` klasörüne koyduğunda tüm dünya genelindeki büyük havalimanları (`large_airport`) otomatik olarak sisteme dahil edilebilmektedir.

### C) 53 Küresel Merkez, Türkiye Hub'ları ve Ekipman Şartnamesi
- **Türkiye Çıkış Merkezleri (`data/multimodal_data.py`):**
  - **4 Deniz Limanı:** Mersin Uluslararası Limanı (MIP), İzmir Alsancak, Ambarlı (Marport/Kumport), Filyos.
  - **3 Havalimanı:** Ankara Esenboğa (`ESB`), İstanbul Havalimanı Kargo (`IST`), Ankara Etimesgut.
  - **2 Demiryolu Terminali:** Ankara Marşandiz (TCDD RO-LA/Blok Tren), Eskişehir Hasanbey.
- **53 Küresel Ticaret Merkezi:** Kuzey Amerika, Güney Amerika, Japonya, Çin & Doğu Asya, Avrupa, Afrika, Orta Doğu ve Okyanusya bölgelerinde hem varış limanı (`nautical_miles_from_mersin`, transit gün) hem varış havalimanı (`flight_hours`) ve son kilometre (`last_mile_km`) parametreleriyle tanımlıdır.
- **Ekipman & Kapasite Veri Seti (`equipment_specs.json`):** 9 farklı karayolu çekici/dorse tipi (Tenteli 90 m³/24t, Mega 100 m³/24t, Frigorifik 85 m³/22t, Konteyner Şasi 33.2–76.3 m³/26–30t, Sal Dorse 26t, Damper 32 m³/27t, Kimyasal ADR Tanker 38 m³/26t, Gıda/Akaryakıt Tankeri 40 m³/26.5t, 10 Teker Kamyon 55 m³/20t) ve konteyner şasi konfigürasyon kuralları.
- **Emisyon & Maliyet Parametreleri (EN 16258):** `road_truck`: `62.0 g CO₂/ton·km`, `road_chassis`: `58.0`, `sea_container`: `14.0`, `sea_roro`: `16.0`, `rail_intermodal`: `22.0`, `air_cargo`: `520.0`.

---

## 4. Faz Faz Geliştirme Süreci & Mühendislik Günlüğü

Proje rastgele tek parça kod değil, **5 disiplinli faz** hâlinde ve gerçek saha/teknik hatalar çözülerek geliştirilmiştir:

| Faz | Kapsam ve Kazanımlar | Karşılaşılan Teknik Sorun & Mühendislik Çözümü |
| :--- | :--- | :--- |
| **Faz 1: Çekirdek Motor** | Python/Flask API, OSRM gerçek yol mesafesi, Haversine yedekleme, tek araç TSP/A* rotalama (`test_faz1.py`). | OSRM sunucu erişim kesintilerine karşı otomatik Haversine kıvrım faktörlü dayanıklı (fail-safe) mesafe matrisi kuruldu. |
| **Faz 2: Akıllı Filo (CVRP) & İrsaliye** | Clarke-Wright Savings + 2-Opt, soğuk zincir/ağır yük araç uyumluluk kontrolü, tonaj/hacim doluluk çubukları, yazdırılabilir Sevk İrsaliyesi (`test_faz2.py`). | Standart tenteli aracın soğuk zincir yükü alması engellendi; yük tipine göre çoklu filo otomatik ayrıştırıldı. |
| **Faz 3: Web Kokpiti & Çift Çalışma Modu** | İnteraktif Leaflet harita arayüzü (`templates/index.html`) ve `baslat.bat`. | **`index.html` Doğrudan Açma Sorunu (`file:///`):** Sunucu olmadan API'ler 404 verince hem 1-tıkla Flask başlatan `baslat.bat` hem de tamamen tarayıcıda çalışan sunucusuz `optiroute_web.html` geliştirildi. |
| **Faz 4: Harita Krizlerinin Çözümü, Yeşil Tema & 3 Bacaklı Zincir** | "Yeşil Lojistik" zümrüt teması, `equipment_specs.json`, Chargeable Weight, 3 Bacaklı Multimodal Zincir. | **1) OSM `403 Access Block`** ve **2) CartoDB `"API Key Required"`** engelleri; API anahtarsız **Esri World Street Map**, **Esri Uydu** ve **OSM Fransa CDN** katmanlarıyla aşıldı.<br>**3) Avustralya'ya Tırla Gitme Hatası:** Okyanus aşırı rotalarda kesintisiz karayolu kontrolü getirilerek **Şasi + Gemi/Uçak + Şasi** zinciri kuruldu. |
| **Faz 5: Küresel Ölçeklenme & Bağımsız Hızlı A→B Aracı** | **53 küresel merkez**, CVRP'de denizaşırı otomatik red (`OVERSEAS_REJECTED`), **3.662 Pub. 150 limanı**, **41+ OurAirports havalimanı** ve bağımsız **`hizli_hesapla.html`** (`/hizli-hesapla`). | Şehir içi CVRP moduna Ankara→Boston gibi denizaşırı nokta girildiğinde sistemin yol çizmeye devam etmesi engellendi (HTTP 400 + tek tıkla 3 Bacaklı Zincire aktarma). Ankara ESB → Sydney SYD gibi anlık A→duraklar→B hesapları için sade ekran ayrıştırıldı. |

---

## 5. TTO Değerlendirme Kurulu İçin "İtiraz Kalkanı" (Soru & Cevap Matrisi)

TTO uzmanlarından veya hakemlerden gelebilecek tipik eleştirilere verilecek net yanıtlar:

| TTO İtirazı / Sorusu | Verilecek Güçlü ve Somut Yanıt |
| :--- | :--- |
| **"Harita ve rota zaten var, ne gerek var?"** | *"Harita yalnızca görselleştirme aracıdır; bizim ürettiğimiz değer, arka plandaki lojistik kısıt motorudur. Google Maps Ankara'dan Boston'a tır rotası çizmeye çalışır veya liman çıkışına kapalı kasa dorse gönderir. Sistemimiz kesintisiz karayolu yoksa karayolunu reddeder, `equipment_specs.json` kurallarıyla şasi/frigo eşler ve `333 / 1000 / 167` katsayılarıyla Chargeable Weight navlun tahkimi yapar."* |
| **"Yazılım projesinden patent veya faydalı model çıkar mı?"** | *"Arayüze patent alınmaz; ancak teknik bir lojistik problemini çözen **Çok Kriterli Karar Destek Mekanizması** (Fiziksel Yol Sürekliliği Denetimi + Ekipman/Konteyner Uyumluluk Kuralları + Dinamik Risk & Karbon Vergisi Optimizasyonu) birleşik bir teknik yöntem olarak Faydalı Model / Patent incelemesine ve TÜBİTAK 2209-A/B Ar-Ge desteğine uygundur."* |
| **"Gerçek veriniz var mı, yoksa elle 5 örnek mi girdiniz?"** | *"250 sayfalık NGA Pub. 150 World Port Index dokümanını kendi yazdığımız Python veri boru hattıyla işleyerek **3.662 küresel limanı** (54 Türkiye limanı dahil) JSON'a çıkardık. Havalimanları için **OurAirports** açık veri setini entegre ettik ve **53 küresel merkezi** transit gün/deniz mili değerleriyle tanımladık."* |
| **"Piyasada kim kullanır, ticarileşme potansiyeli nedir?"** | *"Hedef kitlemiz büyük kurumsal ERP'lere milyonluk lisans ödeyemeyen **ihracatçı KOBİ'ler, freight forwarder firmalar ve OSB lojistik merkezleridir** (ör. OSTİM). Özellikle AB Sınırda Karbon Düzenleme Mekanizması (**CBAM/SKDM**) kapsamında ihracatçı firmalar sevkiyat bazlı CO₂ ve alternatif mod raporu sunmak zorunda kalmaktadır."* |

---

## 6. Gelecek Fazlar ve Eklenebilecek Özellikler (Ar-Ge Yol Haritası)

Projenin mevcut çekirdeği üzerine eklenmek üzere tasarlanan, **özgünlüğü ve patentlenebilirlik değerini doğrudan yükseltecek** sıradaki geliştirme başlıkları aşağıdadır:

### 6.1. Deniz Güvenliği & Korsanlık Riski Koridor Analizi (Somali / Aden Körfezi → Ümit Burnu Alternatifi)
- **Problem:** Kızıldeniz, Bab el-Mandeb Boğazı ve Somali açıkları (Yüksek Riskli Deniz Alanı - HRA) denizyolu taşımalarında gemi kaçırma/korsanlık ve güvenlik riski taşımaktadır.
- **Eklenecek Mekanizma:** Denizyolu rotası riskli deniz poligonlarından geçtiğinde sistem **otomatik yüksek risk uyarısı** verecek ve aynı ekranda iki rotayı kıyaslayacaktır:
  - *Kısa/Riskli Hat (Süveyş & Aden Körfezi):* Kısa mesafe ve süre, ancak yüksek güvenlik/sigorta (War Risk Premium) riski.
  - *Güvenli Alternatif Hat (Ümit Burnu / Cape of Good Hope):* Gemi güvenliğini sağlarken **ekstra deniz mili, ekstra transit gün, artan yakıt gideri (Litre) ve artan CO₂ emisyonu** farkını kullanıcıya net sayılarla sunması.

### 6.2. Ağır Vasıta Karayolu Kısıt Verisi (Gerçekçi Karayolu Mühendisliği)
- **Fiziksel Yol Kısıtları:** Binek araç haritalarında olmayan **köprü/tünel yükseklik sınırı (gabari), dingil/tonaj limitleri ve ADR (Tehlikeli Madde) tünel yasakları**nın rota grafına eklenmesi.
- **Takograf Mevzuatı:** Sürücü çalışma saatleri (4.5 saat sürüş → 45 dk mola, günlük 9 saat sürüş → 11 saat dinlenme) dahil edilerek gerçekçi **ETA (Tahmini Varış Zamanı)** hesaplanması.
- **Sınır Kapısı & Gümrük Bekleme Verileri:** Kapıkule, Hamzabeyli, Habur, Sarp gibi kara sınır kapılarındaki ortalama kuyruk/bekleme sürelerinin yol süresine eklenmesi.

### 6.3. Demiryolu (RO-LA / Orta Koridor) 4. Mod Entegrasyonu
- Mevcut `DOMESTIC_HUBS["rail_terminals"]` (Ankara Marşandiz, Eskişehir Hasanbey) verisinin aktif edilerek Türkiye → Avrupa ve Bakü-Tiflis-Kars (Orta Koridor) hatlarında **Blok Tren / RO-LA** seçeneğinin karayolu ve denizyoluyla CO₂ açısından kıyaslanması.

### 6.4. Incoterms 2020 Maliyet Paylaşımı & AB CBAM Karbon Sertifikası Çıktısı
- 3 bacaklı zincir üzerinde seçilen teslim şekline göre (`EXW`, `FOB`, `CIF`, `DDP`) hangi bacağın ihracatçıya, hangi bacağın ithalatçıya ait olduğunun görsel olarak ayrılması.
- Sevk İrsaliyesi çıktısına ek olarak, **ISO 14083 / GLEC** uyumlu ve tahmini AB Karbon Vergisi (Euro/ton CO₂) tutarını gösteren **Yeşil Lojistik Emisyon Raporu (PDF)** üretimi.
