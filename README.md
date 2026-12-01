# 🌿 OptiRoute AI: Yeşil Lojistik, 3 Bacaklı Küresel Zincir & Hızlı Rota Platformu

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Backend-Flask-green.svg)](https://flask.palletsprojects.com/)
[![Leaflet](https://img.shields.io/badge/Map-Leaflet.js-brightgreen.svg)](https://leafletjs.com/)
[![CS50 AI](https://img.shields.io/badge/Course-CS50%20AI%20Week%200-red.svg)](https://cs50.harvard.edu/ai/)
[![OSTIM Tech](https://img.shields.io/badge/Domain-OSTİM%20Teknik%20Lojistik-orange.svg)](https://www.ostimteknik.edu.tr/)

> **OSTİM Teknik Üniversitesi Lojistik Bölümü** operasyonel saha kuralları ile **Harvard CS50 AI** arama/optimizasyon algoritmalarını birleştiren; **Yeşil Lojistik (CO₂ / yakıt)** odaklı, çok modlu (Multimodal) rota planlama ve filo optimizasyon platformu.

---

## ✨ Öne Çıkan Modüller

### 1. 🌍 3 Bacaklı Küresel Multimodal Zincir (`53 Küresel Merkez`)
Kıtalararası ve denizaşırı sevkiyatlarda (ör. **Ankara → Melbourne, Boston, Tokyo, Şanghay, Rotterdam, Sao Paulo, Cape Town**) sistem kesintisiz karayolu bulunmadığını tespit eder, doğrudan tır/karayolu gönderimini **reddeder** ve otomatik 3 bacaklı zincir kurar:

```mermaid
flowchart LR
    A["Depo (Ankara OSTİM)"] -->|"1. Bacak: Ön Taşıma\nKonteyner Dorsesi (Şasi)\nKarayolu"| B["Çıkış Limanı / Havalimanı\n(Mersin MIP / Esenboğa ESB)"]
    B -->|"2. Bacak: Ana Taşıma\nOkyanus Gemisi (40' HC) veya Kargo Uçağı\nDeniz Mili / Uçuş Süresi"| C["Varış Limanı / Havalimanı\n(53 Küresel Merkez)"]
    C -->|"3. Bacak: Son Taşıma\nYerel Konteyner Şasisi\nLast-Mile"| D["Nihai Teslimat Adresi"]
```

- **Bölgeler:** Kuzey Amerika, Güney Amerika, Japonya, Çin & Doğu Asya, Avrupa, Afrika, Ortadoğu ve Okyanusya dahil **53 küresel ticaret merkezi**.
- **Ekipman Kısıtları ([`equipment_specs.json`](equipment_specs.json)):** Liman transferi bacaklarında kapalı tenteli tır yerine otomatik **Konteyner Dorsesi (Şasi)** atanır; soğuk zincir yüklerinde **Frigorifik Tır** zorunlu tutulur.

### 2. 🚛 Şehir İçi Akıllı Filo (CVRP) & Denizaşırı Otomatik Red
- **Algoritma ([`core/cvrp_optimizer.py`](core/cvrp_optimizer.py)):** Clarke-Wright Savings + CS50 AI 2-Opt tur iyileştirmesi.
- **Kesintisiz Karayolu Denetimi:** Kullanıcı Şehir İçi / Filo (CVRP) sekmesinde Ankara deposundan Boston, Tokyo veya Melbourne gibi denizaşırı bir durak eklerse sistem karayolu çözümünü **HTTP 400 (`OVERSEAS_REJECTED`)** ile reddeder ve tek tıkla **"3 Bacaklı Küresel Zincire Aktar"** seçeneği sunar.

### 3. ⚡ Bağımsız Hızlı A → B Hesaplayıcı ([`hizli_hesapla.html`](hizli_hesapla.html))
Ana filo planlamasından bağımsız, sade ve hızlı hesaplama ekranı (`/hizli-hesapla` veya doğrudan `hizli_hesapla.html`):
- **A Noktası**, **opsiyonel ara duraklar (`+ Ara Durak Ekle`)** ve **B Noktası** seçimi (ör. *Ankara Esenboğa Havalimanı `ESB` → Sydney Havalimanı `SYD`*).
- **3 Taşıma Modu:** Havayolu (Kargo Uçağı), Denizyolu (Süveyş/Malakka/Cebelitarık deniz koridoru destekli Konteyner Gemisi) ve Karayolu (Tır).
- **Anlık 4 KPI Çıktısı:**
  1. **Toplam Kilometre (`km` & Deniz/Hava Mili `NM`)**
  2. **Toplam Süre** (*Hava değişimleri hariç nominal seyir süresi*)
  3. **Toplam CO₂ Emisyonu (`kg` / `ton`)**
  4. **Tahmini Yakıt Gideri (`Litre`)**

### 4. ⚓ Dünya Limanları (NGA Pub. 150) & Havalimanları (OurAirports)
- **[`data/world_ports_pub150.json`](data/world_ports_pub150.json):** NGA *World Port Index (Pub. 150)* kaynağından [`scripts/extract_wpi_ports.py`](scripts/extract_wpi_ports.py) ile çıkarılmış **3.662 küresel liman** (54 Türkiye limanı dahil).
- **[`data/world_airports.json`](data/world_airports.json):** Öncelikli 41 uluslararası havalimanı (`ESB`, `IST`, `SYD`, `MEL`, `BOS`, `JFK`, `NRT`, `PVG`, `FRA` vb.) + `davidmegginson/ourairports-data` (`airports.csv`) içe aktarma desteği ([`scripts/import_ourairports.py`](scripts/import_ourairports.py)).

---

## ⚖️ Ücretlendirilebilir Ağırlık (Chargeable Weight) Kuralları

| Taşıma Modu | Hacim Dönüşüm Standardı | Hesaplama Formülü |
| :--- | :--- | :--- |
| **Karayolu (FTL / LTL)** | $1\text{ m}^3 = 333\text{ kg}$ | $\max(\text{Brüt Ağırlık},\ \text{Hacim} \times 333)$ |
| **Denizyolu (LCL W/M)** | $1\text{ m}^3 = 1.000\text{ kg}$ | $\max(\text{Brüt Ağırlık},\ \text{Hacim} \times 1000)$ |
| **Havayolu (IATA)** | $1\text{ m}^3 = 167\text{ kg}$ | $\max(\text{Brüt Ağırlık},\ \text{Hacim} \times 167)$ |

---

## 📖 Geliştirme Günlüğü (Faz 1 – Faz 5)

| Karşılaşılan Sorun | Kök Neden | Uygulanan Çözüm |
| :--- | :--- | :--- |
| **1. `index.html` Çift Tıklama Hatası** | `file:///` üzerinden Flask API'lerine ulaşılamadı. | Tek tıkla sunucu başlatan [`baslat.bat`](baslat.bat) ve sunucusuz çalışan [`optiroute_web.html`](optiroute_web.html) oluşturuldu. |
| **2. Haritada `403 Access Block`** | OpenStreetMap karo sunucusu yerel dosya isteklerini engelledi. | **Esri World Street Map**, **Esri Uydu** ve **OSM Fransa CDN** katmanlarına geçildi. |
| **3. Haritada `API Key Required`** | CartoDB karolara filigran bastı. | API anahtarı gerektirmeyen açık katmanlar varsayılan yapıldı. |
| **4. Denizaşırı Rotalarda Tır Ataması** | Kıtalararası/ada kontrolü yoktu (`Ankara → Melbourne/Boston`). | Hem Multimodal hem CVRP moduna **kesintisiz karayolu bariyeri** ve otomatik aktarma eklendi. |
| **5. Küresel Liman & Havalimanı Kapsamı** | Sadece 5 örnek hedef tanımlıydı. | 53 küresel hedef, 3.662 Pub. 150 limanı ve OurAirports uyumlu Hızlı A→B Hesaplayıcı eklendi. |

---

## 🚀 Kurulum ve Çalıştırma

### Seçenek A: Kurulumsuz / Doğrudan Tarayıcıda
- Ana uygulama: [`optiroute_web.html`](optiroute_web.html) dosyasına çift tıklayın.
- Hızlı A→B hesaplayıcı: [`hizli_hesapla.html`](hizli_hesapla.html) dosyasına çift tıklayın.

### Seçenek B: Python Flask Sunucusu ile
```bash
pip install -r requirements.txt
python app.py
```
Ardından tarayıcıda açın:
- Ana Kokpit: `http://127.0.0.1:5000/`
- Hızlı A→B Hesaplayıcı: `http://127.0.0.1:5000/hizli-hesapla`

*(Windows kullanıcıları doğrudan [`baslat.bat`](baslat.bat) dosyasına çift tıklayabilir.)*

### Opsiyonel: Tüm OurAirports Meydanlarını Yükleme
1. [`davidmegginson/ourairports-data`](https://github.com/davidmegginson/ourairports-data) reposundan `airports.csv` dosyasını indirip `data/airports.csv` yoluna koyun.
2. Çalıştırın:
```bash
python scripts/import_ourairports.py
```

---

## 📁 Klasör Yapısı

```text
├── app.py                        # Flask sunucusu ve REST API uç noktaları
├── optiroute_web.html            # Sunucusuz çalışan tek-sayfa Yeşil Lojistik uygulaması
├── hizli_hesapla.html            # Bağımsız A -> Duraklar -> B mesafe/süre/CO2/yakıt aracı
├── equipment_specs.json          # Dorse, konteyner, soğuk zincir ve hacim kuralları
├── baslat.bat                    # Windows tek-tık başlatıcı
├── requirements.txt              # Python bağımlılıkları
├── core/
│   ├── cvrp_optimizer.py         # Clarke-Wright + 2-Opt + denizaşırı karayolu kontrolü
│   ├── multimodal_optimizer.py   # 3 bacaklı zincir, chargeable weight ve CO2 hesabı
│   ├── optimizer.py              # Temel TSP/A* rota çözücü
│   └── osrm_client.py            # OSRM API istemcisi ve Haversine fallback
├── data/
│   ├── multimodal_data.py        # 53 küresel hedef, TR liman/havalimanı hub'ları
│   ├── sample_data.py            # Örnek Ankara OSB durakları ve araç profilleri
│   ├── world_ports_pub150.json   # NGA Pub. 150 (3.662 dünya limanı)
│   └── world_airports.json       # Küresel kargo havalimanları
├── scripts/
│   ├── extract_wpi_ports.py      # Pub. 150 PDF -> JSON liman çıkarıcı
│   └── import_ourairports.py     # OurAirports CSV -> JSON dönüştürücü
├── static/                       # CSS ve istemci JS dosyaları
└── templates/index.html          # Flask web arayüzü
```

---

## 🧭 Yol Haritası (Lojistik & TTO / Ar-Ge Hedefleri)
- **Deniz Güvenliği & Riskli Boğaz Alternatifleri (Somali / Aden Körfezi / Kızıldeniz):** Korsanlık ve güvenlik riski taşıyan sulardan geçen deniz rotalarında otomatik risk uyarısı verip **Ümit Burnu (Cape of Good Hope)** alternatifinin ekstra mesafe (NM), gün, yakıt ve CO₂ farkını kıyaslama.
- **Karayolu Fiziksel Kısıt & Ağır Vasıta Verisi:** Köprü yüksekliği, aks/tonaj sınırı, ADR tehlikeli madde tünel yasağı ve sınır kapısı bekleme süreleri.
- **Incoterms 2020 & Karbon Raporu:** `FOB / CIF / DDP` maliyet paylaşımı ve ISO 14083 / GLEC uyumlu karbon sertifikası çıktısı.
