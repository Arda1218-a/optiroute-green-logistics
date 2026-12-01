"""
Çok Modlu (Multimodal / Intermodal) Taşımacılık ve Yeşil Lojistik Veri Seti
OSTİM Teknik Lojistik Bölümü Müfredatına ve equipment_specs.json Standartlarına Uygun
Genişletilmiş Küresel Limanlar, Havalimanları ve 3 Bacaklı Koridor Verileri
(Japonya, Çin, Kuzey & Güney Amerika, Avrupa, Afrika, Orta Doğu, Okyanusya)
"""

# Stratejik Çıkış ve Aktarma Merkezleri (Türkiye)
DOMESTIC_HUBS = {
    "ports": [
        {
            "id": "port_mersin",
            "name": "Mersin Uluslararası Limanı (MIP)",
            "city": "Mersin",
            "lat": 36.7997,
            "lng": 34.6415,
            "role": "Akdeniz & Okyanus Ana Çıkış Limanı",
            "rail_connected": True
        },
        {
            "id": "port_alsancak",
            "name": "İzmir Alsancak Limanı",
            "city": "İzmir",
            "lat": 38.4419,
            "lng": 27.1472,
            "role": "Ege & Avrupa Ro-Ro Limanı",
            "rail_connected": True
        },
        {
            "id": "port_ambarli",
            "name": "Ambarlı Liman Tesisleri (Marport / Kumport)",
            "city": "İstanbul",
            "lat": 40.9681,
            "lng": 28.6947,
            "role": "Marmara Konteyner Merkezi",
            "rail_connected": False
        },
        {
            "id": "port_filyos",
            "name": "Filyos Limanı (Karadeniz Çıkışı)",
            "city": "Zonguldak",
            "lat": 41.5647,
            "lng": 32.0314,
            "role": "Karadeniz & Hazar Çıkışı",
            "rail_connected": True
        }
    ],
    "airports": [
        {
            "id": "air_esb",
            "name": "Ankara Esenboğa Havalimanı Kargo (ESB)",
            "city": "Ankara",
            "lat": 40.1281,
            "lng": 32.9950,
            "role": "İç Anadolu Hava Kargo Çıkış Hub'ı"
        },
        {
            "id": "air_ist",
            "name": "İstanbul Havalimanı Kargo (İGA Cargo)",
            "city": "İstanbul",
            "lat": 41.2753,
            "lng": 28.7519,
            "role": "Küresel Aktarma ve Geniş Gövde Kargo Hub'ı"
        },
        {
            "id": "air_ankara_etimesgut",
            "name": "Ankara Etimesgut Lojistik / Askeri Kargo",
            "city": "Ankara",
            "lat": 39.9498,
            "lng": 32.6886,
            "role": "Bölgesel Hava Kargo Merkezi"
        }
    ],
    "rail_terminals": [
        {
            "id": "rail_marsandiz",
            "name": "Ankara Marşandiz Lojistik Köyü (TCDD)",
            "city": "Ankara",
            "lat": 39.9439,
            "lng": 32.7369,
            "role": "RO-LA ve Blok Konteyner Tren Terminali"
        },
        {
            "id": "rail_hasanbey",
            "name": "Eskişehir Hasanbey Lojistik Merkezi",
            "city": "Eskişehir",
            "lat": 39.7892,
            "lng": 30.6558,
            "role": "İntermodal Demiryolu Aktarma Hub'ı"
        }
    ]
}

# Genişletilmiş Küresel Varış Noktaları
GLOBAL_DESTINATIONS = [
    # =========================================================================
    # 1. KUZEY AMERİKA (ABD & KANADA) - Kesintisiz karayolu YOK, CVRP'de Reddedilir!
    # =========================================================================
    {
        "id": "dest_boston",
        "name": "Boston (Massachusetts), ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 42.3601,
        "lng": -71.0589,
        "entry_port": {
            "name": "Port of Boston (Conley Container Terminal)",
            "lat": 42.3375,
            "lng": -71.0289,
            "nautical_miles_from_mersin": 5200,
            "sea_transit_days": 18
        },
        "entry_airport": {
            "name": "Boston Logan International Cargo (BOS)",
            "lat": 42.3656,
            "lng": -71.0096,
            "flight_hours": 12
        },
        "last_mile_km": 24.0
    },
    {
        "id": "dest_newyork",
        "name": "New York / New Jersey, ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 40.7128,
        "lng": -74.0060,
        "entry_port": {
            "name": "Port of New York & New Jersey (APM / Maher)",
            "lat": 40.6720,
            "lng": -74.1250,
            "nautical_miles_from_mersin": 5100,
            "sea_transit_days": 17
        },
        "entry_airport": {
            "name": "JFK International Cargo Terminal (JFK)",
            "lat": 40.6413,
            "lng": -73.7781,
            "flight_hours": 11
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_losangeles",
        "name": "Los Angeles / Long Beach (Kaliforniya), ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 34.0522,
        "lng": -118.2437,
        "entry_port": {
            "name": "Port of Los Angeles & Long Beach (Pasifik Kapısı)",
            "lat": 33.7432,
            "lng": -118.2673,
            "nautical_miles_from_mersin": 9800,
            "sea_transit_days": 32
        },
        "entry_airport": {
            "name": "Los Angeles World Cargo (LAX)",
            "lat": 33.9416,
            "lng": -118.4085,
            "flight_hours": 16
        },
        "last_mile_km": 40.0
    },
    {
        "id": "dest_houston",
        "name": "Houston (Teksas), ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 29.7604,
        "lng": -95.3698,
        "entry_port": {
            "name": "Port of Houston (Barbours Cut Container Terminal)",
            "lat": 29.6842,
            "lng": -95.0067,
            "nautical_miles_from_mersin": 6100,
            "sea_transit_days": 20
        },
        "entry_airport": {
            "name": "George Bush Intercontinental Cargo (IAH)",
            "lat": 29.9902,
            "lng": -95.3368,
            "flight_hours": 14
        },
        "last_mile_km": 38.0
    },
    {
        "id": "dest_savannah",
        "name": "Savannah / Atlanta (Georgia), ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 32.0809,
        "lng": -81.0912,
        "entry_port": {
            "name": "Port of Savannah (Garden City Terminal)",
            "lat": 32.1325,
            "lng": -81.1492,
            "nautical_miles_from_mersin": 5400,
            "sea_transit_days": 18
        },
        "entry_airport": {
            "name": "Atlanta Hartsfield-Jackson Cargo (ATL)",
            "lat": 33.6407,
            "lng": -84.4277,
            "flight_hours": 13
        },
        "last_mile_km": 32.0
    },
    {
        "id": "dest_chicago",
        "name": "Chicago (Illinois), ABD",
        "country": "ABD",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 41.8781,
        "lng": -87.6298,
        "entry_port": {
            "name": "Port of Chicago / Great Lakes Intermodal Hub",
            "lat": 41.7147,
            "lng": -87.5683,
            "nautical_miles_from_mersin": 5600,
            "sea_transit_days": 21
        },
        "entry_airport": {
            "name": "Chicago O'Hare International Cargo (ORD)",
            "lat": 41.9742,
            "lng": -87.9073,
            "flight_hours": 13
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_vancouver",
        "name": "Vancouver (British Columbia), Kanada",
        "country": "Kanada",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 49.2827,
        "lng": -123.1207,
        "entry_port": {
            "name": "Port of Vancouver (Roberts Bank Superport)",
            "lat": 49.0200,
            "lng": -123.1500,
            "nautical_miles_from_mersin": 10200,
            "sea_transit_days": 34
        },
        "entry_airport": {
            "name": "Vancouver International Cargo (YVR)",
            "lat": 49.1967,
            "lng": -123.1815,
            "flight_hours": 15
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_montreal",
        "name": "Montreal (Quebec), Kanada",
        "country": "Kanada",
        "region": "Kuzey Amerika",
        "is_overseas": True,
        "lat": 45.5017,
        "lng": -73.5673,
        "entry_port": {
            "name": "Port of Montreal (St. Lawrence Seaway Container Terminal)",
            "lat": 45.5400,
            "lng": -73.5200,
            "nautical_miles_from_mersin": 4900,
            "sea_transit_days": 16
        },
        "entry_airport": {
            "name": "Montreal Pierre Elliott Trudeau Cargo (YUL)",
            "lat": 45.4706,
            "lng": -73.7408,
            "flight_hours": 11
        },
        "last_mile_km": 28.0
    },

    # =========================================================================
    # 2. GÜNEY AMERİKA - Kesintisiz karayolu YOK, CVRP'de Reddedilir!
    # =========================================================================
    {
        "id": "dest_santos",
        "name": "Santos / São Paulo, Brezilya",
        "country": "Brezilya",
        "region": "Güney Amerika",
        "is_overseas": True,
        "lat": -23.9618,
        "lng": -46.3322,
        "entry_port": {
            "name": "Port of Santos (Güney Amerika'nın En Büyük Limanı)",
            "lat": -23.9535,
            "lng": -46.3009,
            "nautical_miles_from_mersin": 5800,
            "sea_transit_days": 21
        },
        "entry_airport": {
            "name": "São Paulo Guarulhos Cargo Hub (GRU)",
            "lat": -23.4356,
            "lng": -46.4731,
            "flight_hours": 15
        },
        "last_mile_km": 55.0
    },
    {
        "id": "dest_buenosaires",
        "name": "Buenos Aires, Arjantin",
        "country": "Arjantin",
        "region": "Güney Amerika",
        "is_overseas": True,
        "lat": -34.6037,
        "lng": -58.3816,
        "entry_port": {
            "name": "Puerto de Buenos Aires (Rio de la Plata)",
            "lat": -34.5833,
            "lng": -58.3667,
            "nautical_miles_from_mersin": 6600,
            "sea_transit_days": 24
        },
        "entry_airport": {
            "name": "Ezeiza International Cargo (EZE)",
            "lat": -34.8222,
            "lng": -58.5358,
            "flight_hours": 17
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_sanantonio",
        "name": "San Antonio / Santiago, Şili",
        "country": "Şili",
        "region": "Güney Amerika",
        "is_overseas": True,
        "lat": -33.5833,
        "lng": -71.6167,
        "entry_port": {
            "name": "Port of San Antonio (Şili Pasifik Konteyner Kapısı)",
            "lat": -33.5850,
            "lng": -71.6200,
            "nautical_miles_from_mersin": 7900,
            "sea_transit_days": 28
        },
        "entry_airport": {
            "name": "Santiago Arturo Merino Benítez Cargo (SCL)",
            "lat": -33.3930,
            "lng": -70.7858,
            "flight_hours": 18
        },
        "last_mile_km": 45.0
    },
    {
        "id": "dest_callao",
        "name": "Callao / Lima, Peru",
        "country": "Peru",
        "region": "Güney Amerika",
        "is_overseas": True,
        "lat": -12.0565,
        "lng": -77.1181,
        "entry_port": {
            "name": "Port of Callao (DP World & APM Terminals)",
            "lat": -12.0500,
            "lng": -77.1500,
            "nautical_miles_from_mersin": 7200,
            "sea_transit_days": 26
        },
        "entry_airport": {
            "name": "Lima Jorge Chávez Cargo Hub (LIM)",
            "lat": -12.0219,
            "lng": -77.1143,
            "flight_hours": 17
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_cartagena",
        "name": "Cartagena / Bogota, Kolombiya",
        "country": "Kolombiya",
        "region": "Güney Amerika",
        "is_overseas": True,
        "lat": 10.3910,
        "lng": -75.4794,
        "entry_port": {
            "name": "Port of Cartagena (Karayip Konteyner Aktarma Limanı)",
            "lat": 10.4000,
            "lng": -75.5200,
            "nautical_miles_from_mersin": 5300,
            "sea_transit_days": 18
        },
        "entry_airport": {
            "name": "Bogota El Dorado Cargo Hub (BOG)",
            "lat": 4.7016,
            "lng": -74.1469,
            "flight_hours": 14
        },
        "last_mile_km": 30.0
    },

    # =========================================================================
    # 3. JAPONYA - Ada ülkesi, kesintisiz karayolu YOK, CVRP'de Reddedilir!
    # =========================================================================
    {
        "id": "dest_tokyo",
        "name": "Tokyo / Yokohama, Japonya",
        "country": "Japonya",
        "region": "Japonya",
        "is_overseas": True,
        "lat": 35.6762,
        "lng": 139.6503,
        "entry_port": {
            "name": "Port of Tokyo / Yokohama Limanı",
            "lat": 35.4430,
            "lng": 139.6380,
            "nautical_miles_from_mersin": 8100,
            "sea_transit_days": 28
        },
        "entry_airport": {
            "name": "Tokyo Narita & Haneda Cargo Hub (NRT/HND)",
            "lat": 35.7720,
            "lng": 140.3929,
            "flight_hours": 12
        },
        "last_mile_km": 28.0
    },
    {
        "id": "dest_kobe_osaka",
        "name": "Kobe / Osaka (Hanshin), Japonya",
        "country": "Japonya",
        "region": "Japonya",
        "is_overseas": True,
        "lat": 34.6901,
        "lng": 135.1955,
        "entry_port": {
            "name": "Port of Kobe / Osaka (Hanshin Port)",
            "lat": 34.6750,
            "lng": 135.2200,
            "nautical_miles_from_mersin": 8000,
            "sea_transit_days": 27
        },
        "entry_airport": {
            "name": "Kansai International Cargo Hub (KIX)",
            "lat": 34.4347,
            "lng": 135.2441,
            "flight_hours": 12
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_nagoya",
        "name": "Nagoya (Chubu), Japonya",
        "country": "Japonya",
        "region": "Japonya",
        "is_overseas": True,
        "lat": 35.1815,
        "lng": 136.9066,
        "entry_port": {
            "name": "Port of Nagoya (Toyota İhracat & Otomotiv Limanı)",
            "lat": 35.0833,
            "lng": 136.8833,
            "nautical_miles_from_mersin": 8050,
            "sea_transit_days": 27
        },
        "entry_airport": {
            "name": "Chubu Centrair Cargo Hub (NGO)",
            "lat": 34.8584,
            "lng": 136.8053,
            "flight_hours": 12
        },
        "last_mile_km": 30.0
    },

    # =========================================================================
    # 4. ÇİN VE DOĞU ASYA - Denizyolu / Havayolu Ana İhracat Merkezleri
    # =========================================================================
    {
        "id": "dest_shanghai",
        "name": "Şanghay (Yangshan), Çin",
        "country": "Çin",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 31.2304,
        "lng": 121.4737,
        "entry_port": {
            "name": "Port of Shanghai (Dünyanın 1 Numaralı Konteyner Limanı)",
            "lat": 30.6277,
            "lng": 122.0644,
            "nautical_miles_from_mersin": 7400,
            "sea_transit_days": 25
        },
        "entry_airport": {
            "name": "Shanghai Pudong Cargo Mega Hub (PVG)",
            "lat": 31.1443,
            "lng": 121.8083,
            "flight_hours": 11
        },
        "last_mile_km": 42.0
    },
    {
        "id": "dest_ningbo",
        "name": "Ningbo-Zhoushan, Çin",
        "country": "Çin",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 29.8683,
        "lng": 121.5440,
        "entry_port": {
            "name": "Port of Ningbo-Zhoushan (Dünyanın En Yüksek Tonajlı Limanı)",
            "lat": 29.8800,
            "lng": 121.8500,
            "nautical_miles_from_mersin": 7450,
            "sea_transit_days": 25
        },
        "entry_airport": {
            "name": "Ningbo Lishe International Cargo (NGB)",
            "lat": 29.8267,
            "lng": 121.4619,
            "flight_hours": 11
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_shenzhen",
        "name": "Shenzhen / Yantian, Çin",
        "country": "Çin",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 22.5431,
        "lng": 114.0579,
        "entry_port": {
            "name": "Port of Shenzhen (Yantian International Container Terminal)",
            "lat": 22.5750,
            "lng": 114.2760,
            "nautical_miles_from_mersin": 7100,
            "sea_transit_days": 24
        },
        "entry_airport": {
            "name": "Shenzhen Bao'an Cargo Hub (SZX)",
            "lat": 22.6393,
            "lng": 113.8107,
            "flight_hours": 10
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_guangzhou",
        "name": "Guangzhou (Nansha), Çin",
        "country": "Çin",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 23.1291,
        "lng": 113.2644,
        "entry_port": {
            "name": "Port of Guangzhou (Nansha Deepwater Port)",
            "lat": 22.7500,
            "lng": 113.6000,
            "nautical_miles_from_mersin": 7150,
            "sea_transit_days": 24
        },
        "entry_airport": {
            "name": "Guangzhou Baiyun Cargo Hub (CAN)",
            "lat": 23.3924,
            "lng": 113.2988,
            "flight_hours": 10
        },
        "last_mile_km": 38.0
    },
    {
        "id": "dest_hongkong",
        "name": "Hong Kong (Kwai Tsing), SAR",
        "country": "Hong Kong",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 22.3193,
        "lng": 114.1694,
        "entry_port": {
            "name": "Port of Victoria / Kwai Tsing Container Terminal",
            "lat": 22.3500,
            "lng": 114.1167,
            "nautical_miles_from_mersin": 7050,
            "sea_transit_days": 24
        },
        "entry_airport": {
            "name": "Hong Kong International Cargo (HKG - Dünyanın 1 Numaralı Hava Kargo Hub'ı)",
            "lat": 22.3080,
            "lng": 113.9185,
            "flight_hours": 10
        },
        "last_mile_km": 20.0
    },
    {
        "id": "dest_busan",
        "name": "Busan, Güney Kore",
        "country": "Güney Kore",
        "region": "Çin & Doğu Asya",
        "is_overseas": True,
        "lat": 35.1796,
        "lng": 129.0756,
        "entry_port": {
            "name": "Port of Busan (Doğu Asya Mega Aktarma Limanı)",
            "lat": 35.1000,
            "lng": 129.0300,
            "nautical_miles_from_mersin": 7800,
            "sea_transit_days": 26
        },
        "entry_airport": {
            "name": "Seoul Incheon Cargo Mega Hub (ICN)",
            "lat": 37.4602,
            "lng": 126.4407,
            "flight_hours": 11
        },
        "last_mile_km": 32.0
    },
    {
        "id": "dest_singapore",
        "name": "Singapur Liman Bölgesi",
        "country": "Singapur",
        "region": "Güneydoğu Asya",
        "is_overseas": True,
        "lat": 1.3521,
        "lng": 103.8198,
        "entry_port": {
            "name": "Port of Singapore (PSA Küresel Aktarma Hub'ı)",
            "lat": 1.2644,
            "lng": 103.8228,
            "nautical_miles_from_mersin": 5150,
            "sea_transit_days": 17
        },
        "entry_airport": {
            "name": "Singapore Changi Cargo Mega Terminal (SIN)",
            "lat": 1.3644,
            "lng": 103.9915,
            "flight_hours": 10
        },
        "last_mile_km": 18.0
    },

    # =========================================================================
    # 5. AVRUPA (ALMANYA, HOLLANDA, BELÇİKA, FRANSA, İSPANYA, İTALYA, İNGİLTERE, YUNANİSTAN)
    # =========================================================================
    {
        "id": "dest_hamburg",
        "name": "Hamburg / Liman Bölgesi, Almanya",
        "country": "Almanya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 53.5511,
        "lng": 9.9937,
        "entry_port": {
            "name": "Port of Hamburg (Almanya'nın Dünyaya Açılan Kapısı)",
            "lat": 53.5320,
            "lng": 9.9650,
            "nautical_miles_from_mersin": 3350,
            "sea_transit_days": 13
        },
        "entry_airport": {
            "name": "Frankfurt / Hamburg Cargo Hub (FRA)",
            "lat": 50.0379,
            "lng": 8.5622,
            "flight_hours": 4
        },
        "last_mile_km": 20.0
    },
    {
        "id": "dest_bremerhaven",
        "name": "Bremerhaven / Bremen, Almanya",
        "country": "Almanya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 53.5417,
        "lng": 8.5833,
        "entry_port": {
            "name": "BLG Container Terminal Bremerhaven (Otomotiv & Konteyner)",
            "lat": 53.5800,
            "lng": 8.5300,
            "nautical_miles_from_mersin": 3400,
            "sea_transit_days": 13
        },
        "entry_airport": {
            "name": "Bremen Airport Cargo (BRE)",
            "lat": 53.0475,
            "lng": 8.7867,
            "flight_hours": 4
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_rotterdam",
        "name": "Rotterdam / Liman Bölgesi, Hollanda",
        "country": "Hollanda",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 51.9244,
        "lng": 4.4777,
        "entry_port": {
            "name": "Port of Rotterdam (Avrupa'nın 1 Numaralı Konteyner Limanı)",
            "lat": 51.9500,
            "lng": 4.1333,
            "nautical_miles_from_mersin": 3150,
            "sea_transit_days": 12
        },
        "entry_airport": {
            "name": "Amsterdam Schiphol Cargo (AMS)",
            "lat": 52.3105,
            "lng": 4.7683,
            "flight_hours": 4
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_antwerp",
        "name": "Anvers (Antwerp-Bruges), Belçika",
        "country": "Belçika",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 51.2194,
        "lng": 4.4025,
        "entry_port": {
            "name": "Port of Antwerp-Bruges (Avrupa'nın 2. Büyük Limanı)",
            "lat": 51.2800,
            "lng": 4.3200,
            "nautical_miles_from_mersin": 3200,
            "sea_transit_days": 12
        },
        "entry_airport": {
            "name": "Liège Airport Cargo Hub (LGG - Avrupa E-Ticaret Hub'ı)",
            "lat": 50.6374,
            "lng": 5.4432,
            "flight_hours": 4
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_lehavre",
        "name": "Le Havre / Paris, Fransa",
        "country": "Fransa",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 49.4944,
        "lng": 0.1079,
        "entry_port": {
            "name": "HAROPA Port of Le Havre (Fransa Atlantik Kapısı)",
            "lat": 49.4820,
            "lng": 0.1250,
            "nautical_miles_from_mersin": 2950,
            "sea_transit_days": 11
        },
        "entry_airport": {
            "name": "Paris Charles de Gaulle Cargo (CDG)",
            "lat": 49.0097,
            "lng": 2.5479,
            "flight_hours": 4
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_marseille",
        "name": "Marsilya-Fos, Fransa",
        "country": "Fransa",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 43.2965,
        "lng": 5.3698,
        "entry_port": {
            "name": "Port of Marseille-Fos (Fransa Akdeniz Kapısı)",
            "lat": 43.4300,
            "lng": 4.8900,
            "nautical_miles_from_mersin": 1400,
            "sea_transit_days": 5
        },
        "entry_airport": {
            "name": "Marseille Provence Cargo (MRS)",
            "lat": 43.4367,
            "lng": 5.2150,
            "flight_hours": 3
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_valencia",
        "name": "Valensiya, İspanya",
        "country": "İspanya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 39.4699,
        "lng": -0.3763,
        "entry_port": {
            "name": "Port of Valencia (İspanya'nın Lider Konteyner Limanı)",
            "lat": 39.4447,
            "lng": -0.3167,
            "nautical_miles_from_mersin": 1650,
            "sea_transit_days": 6
        },
        "entry_airport": {
            "name": "Madrid Barajas Cargo Hub (MAD)",
            "lat": 40.4839,
            "lng": -3.5680,
            "flight_hours": 4
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_barcelona",
        "name": "Barselona, İspanya",
        "country": "İspanya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 41.3879,
        "lng": 2.1699,
        "entry_port": {
            "name": "Port of Barcelona (Katalonya Konteyner Limanı)",
            "lat": 41.3500,
            "lng": 2.1600,
            "nautical_miles_from_mersin": 1550,
            "sea_transit_days": 6
        },
        "entry_airport": {
            "name": "Barcelona El Prat Cargo (BCN)",
            "lat": 41.2974,
            "lng": 2.0833,
            "flight_hours": 4
        },
        "last_mile_km": 20.0
    },
    {
        "id": "dest_algeciras",
        "name": "Algeciras, İspanya",
        "country": "İspanya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 36.1408,
        "lng": -5.4562,
        "entry_port": {
            "name": "Port of Algeciras (Cebelitarık Boğazı Stratejik Mega Hub)",
            "lat": 36.1300,
            "lng": -5.4300,
            "nautical_miles_from_mersin": 1950,
            "sea_transit_days": 7
        },
        "entry_airport": {
            "name": "Sevilla / Malaga Cargo (AGP)",
            "lat": 36.6749,
            "lng": -4.4991,
            "flight_hours": 4
        },
        "last_mile_km": 28.0
    },
    {
        "id": "dest_trieste",
        "name": "Trieste / Cenova, İtalya",
        "country": "İtalya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 45.6495,
        "lng": 13.7768,
        "entry_port": {
            "name": "Port of Trieste (Türkiye-Avrupa Ro-Ro & Tren Hub'ı)",
            "lat": 45.6495,
            "lng": 13.7768,
            "nautical_miles_from_mersin": 1280,
            "sea_transit_days": 3
        },
        "entry_airport": {
            "name": "Milano Malpensa Cargo (MXP)",
            "lat": 45.6301,
            "lng": 8.7255,
            "flight_hours": 3
        },
        "last_mile_km": 20.0
    },
    {
        "id": "dest_genoa",
        "name": "Cenova (Ligurya), İtalya",
        "country": "İtalya",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 44.4056,
        "lng": 8.9463,
        "entry_port": {
            "name": "Port of Genoa (Vado Gateway / Ligurya Denizi)",
            "lat": 44.4100,
            "lng": 8.9000,
            "nautical_miles_from_mersin": 1350,
            "sea_transit_days": 4
        },
        "entry_airport": {
            "name": "Genoa Cristoforo Colombo (GOA)",
            "lat": 44.4133,
            "lng": 8.8375,
            "flight_hours": 3
        },
        "last_mile_km": 22.0
    },
    {
        "id": "dest_felixstowe",
        "name": "Felixstowe / Londra, İngiltere",
        "country": "İngiltere",
        "region": "Avrupa",
        "is_overseas": True,  # Ada ülkesi, Manş Denizi geçişi gerekir
        "lat": 51.9639,
        "lng": 1.3511,
        "entry_port": {
            "name": "Port of Felixstowe (Birleşik Krallık Lider Konteyner Limanı)",
            "lat": 51.9550,
            "lng": 1.3150,
            "nautical_miles_from_mersin": 3100,
            "sea_transit_days": 12
        },
        "entry_airport": {
            "name": "London Heathrow Cargo Mega Hub (LHR)",
            "lat": 51.4700,
            "lng": -0.4543,
            "flight_hours": 4
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_piraeus",
        "name": "Pire (Piraeus) / Atina, Yunanistan",
        "country": "Yunanistan",
        "region": "Avrupa",
        "is_overseas": False,
        "lat": 37.9475,
        "lng": 23.6372,
        "entry_port": {
            "name": "Port of Piraeus (COSCO Akdeniz Mega Aktarma Limanı)",
            "lat": 37.9400,
            "lng": 23.6200,
            "nautical_miles_from_mersin": 620,
            "sea_transit_days": 2
        },
        "entry_airport": {
            "name": "Athens Eleftherios Venizelos Cargo (ATH)",
            "lat": 37.9364,
            "lng": 23.9445,
            "flight_hours": 2
        },
        "last_mile_km": 18.0
    },

    # =========================================================================
    # 6. AFRİKA (FAS, MISIR, GÜNEY AFRİKA, NİJERYA, KENYA, CİBUTİ)
    # =========================================================================
    {
        "id": "dest_tangermed",
        "name": "Tanger Med / Kazablanka, Fas",
        "country": "Fas",
        "region": "Afrika",
        "is_overseas": True,
        "lat": 35.8883,
        "lng": -5.5050,
        "entry_port": {
            "name": "Tanger Med Port (Akdeniz'in En Büyük Konteyner Limanı)",
            "lat": 35.8883,
            "lng": -5.5050,
            "nautical_miles_from_mersin": 2150,
            "sea_transit_days": 8
        },
        "entry_airport": {
            "name": "Casablanca Mohammed V Cargo (CMN)",
            "lat": 33.3675,
            "lng": -7.5899,
            "flight_hours": 5
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_alexandria",
        "name": "İskenderiye / Port Said, Mısır",
        "country": "Mısır",
        "region": "Afrika",
        "is_overseas": True,
        "lat": 31.2001,
        "lng": 29.9187,
        "entry_port": {
            "name": "Port of Alexandria / Port Said (Süveyş Kanalı Çıkışı)",
            "lat": 31.1850,
            "lng": 29.8650,
            "nautical_miles_from_mersin": 450,
            "sea_transit_days": 2
        },
        "entry_airport": {
            "name": "Cairo International Cargo Hub (CAI)",
            "lat": 30.1219,
            "lng": 31.4056,
            "flight_hours": 2
        },
        "last_mile_km": 20.0
    },
    {
        "id": "dest_durban",
        "name": "Durban / Johannesburg, Güney Afrika",
        "country": "Güney Afrika",
        "region": "Afrika",
        "is_overseas": True,
        "lat": -29.8587,
        "lng": 31.0218,
        "entry_port": {
            "name": "Port of Durban (Güney Afrika'nın En İşlek Limanı)",
            "lat": -29.8667,
            "lng": 31.0500,
            "nautical_miles_from_mersin": 5900,
            "sea_transit_days": 22
        },
        "entry_airport": {
            "name": "Johannesburg O.R. Tambo Cargo (JNB)",
            "lat": -26.1392,
            "lng": 28.2460,
            "flight_hours": 11
        },
        "last_mile_km": 45.0
    },
    {
        "id": "dest_capetown",
        "name": "Cape Town, Güney Afrika",
        "country": "Güney Afrika",
        "region": "Afrika",
        "is_overseas": True,
        "lat": -33.9249,
        "lng": 18.4241,
        "entry_port": {
            "name": "Port of Cape Town (Ümit Burnu Konteyner Terminali)",
            "lat": -33.9100,
            "lng": 18.4400,
            "nautical_miles_from_mersin": 6300,
            "sea_transit_days": 23
        },
        "entry_airport": {
            "name": "Cape Town International Cargo (CPT)",
            "lat": -33.9715,
            "lng": 18.6021,
            "flight_hours": 12
        },
        "last_mile_km": 30.0
    },
    {
        "id": "dest_lagos",
        "name": "Lagos (Apapa / Lekki), Nijerya",
        "country": "Nijerya",
        "region": "Afrika",
        "is_overseas": True,
        "lat": 6.5244,
        "lng": 3.3792,
        "entry_port": {
            "name": "Lekki Deep Sea Port / Port of Apapa (Batı Afrika Kapısı)",
            "lat": 6.4200,
            "lng": 3.9600,
            "nautical_miles_from_mersin": 4600,
            "sea_transit_days": 17
        },
        "entry_airport": {
            "name": "Lagos Murtala Muhammed Cargo (LOS)",
            "lat": 6.5774,
            "lng": 3.3212,
            "flight_hours": 8
        },
        "last_mile_km": 35.0
    },
    {
        "id": "dest_mombasa",
        "name": "Mombasa / Nairobi, Kenya",
        "country": "Kenya",
        "region": "Afrika",
        "is_overseas": True,
        "lat": -4.0435,
        "lng": 39.6682,
        "entry_port": {
            "name": "Port of Mombasa (Doğu Afrika Lojistik Kapısı)",
            "lat": -4.0500,
            "lng": 39.6400,
            "nautical_miles_from_mersin": 3700,
            "sea_transit_days": 14
        },
        "entry_airport": {
            "name": "Nairobi Jomo Kenyatta Cargo (NBO)",
            "lat": -1.3192,
            "lng": 36.9278,
            "flight_hours": 7
        },
        "last_mile_km": 40.0
    },
    {
        "id": "dest_djibouti",
        "name": "Cibuti Limanı (Doraleh), Cibuti",
        "country": "Cibuti",
        "region": "Afrika",
        "is_overseas": True,
        "lat": 11.5721,
        "lng": 43.1456,
        "entry_port": {
            "name": "Port of Djibouti (Doraleh Multipurpose Terminal - Kızıldeniz Girişi)",
            "lat": 11.5900,
            "lng": 43.1100,
            "nautical_miles_from_mersin": 1800,
            "sea_transit_days": 6
        },
        "entry_airport": {
            "name": "Djibouti-Ambouli International Cargo (JIB)",
            "lat": 11.5478,
            "lng": 43.1594,
            "flight_hours": 5
        },
        "last_mile_km": 15.0
    },

    # =========================================================================
    # 7. ORTA DOĞU (BAE, SUUDİ ARABİSTAN, KATAR, UMMAN)
    # =========================================================================
    {
        "id": "dest_dubai",
        "name": "Jebel Ali / Dubai, BAE",
        "country": "BAE",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 25.0113,
        "lng": 55.0617,
        "entry_port": {
            "name": "Jebel Ali Port (DP World - Dünyanın En Büyük Yapay Limanı)",
            "lat": 24.9857,
            "lng": 55.0273,
            "nautical_miles_from_mersin": 3400,
            "sea_transit_days": 14
        },
        "entry_airport": {
            "name": "Dubai World Central Cargo (DWC)",
            "lat": 24.8960,
            "lng": 55.1614,
            "flight_hours": 5
        },
        "last_mile_km": 22.0
    },
    {
        "id": "dest_abudhabi",
        "name": "Abu Dabi (Khalifa), BAE",
        "country": "BAE",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 24.4539,
        "lng": 54.3773,
        "entry_port": {
            "name": "Khalifa Port (CSP Abu Dhabi Container Terminal)",
            "lat": 24.8600,
            "lng": 54.6700,
            "nautical_miles_from_mersin": 3450,
            "sea_transit_days": 14
        },
        "entry_airport": {
            "name": "Abu Dhabi Zayed International Cargo (AUH)",
            "lat": 24.4330,
            "lng": 54.6511,
            "flight_hours": 5
        },
        "last_mile_km": 25.0
    },
    {
        "id": "dest_jeddah",
        "name": "Cidde İslam Limanı, Suudi Arabistan",
        "country": "Suudi Arabistan",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 21.4858,
        "lng": 39.1925,
        "entry_port": {
            "name": "Jeddah Islamic Port (Kızıldeniz Ana Konteyner Limanı)",
            "lat": 21.4640,
            "lng": 39.1620,
            "nautical_miles_from_mersin": 1450,
            "sea_transit_days": 5
        },
        "entry_airport": {
            "name": "King Abdulaziz Cargo Hub (JED)",
            "lat": 21.6796,
            "lng": 39.1565,
            "flight_hours": 4
        },
        "last_mile_km": 26.0
    },
    {
        "id": "dest_dammam",
        "name": "Dammam Kral Abdülaziz Limanı, Suudi Arabistan",
        "country": "Suudi Arabistan",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 26.4207,
        "lng": 50.0888,
        "entry_port": {
            "name": "King Abdulaziz Port Dammam (Basra Körfezi Konteyner Kapısı)",
            "lat": 26.4700,
            "lng": 50.1800,
            "nautical_miles_from_mersin": 3550,
            "sea_transit_days": 14
        },
        "entry_airport": {
            "name": "King Fahd International Cargo (DMM)",
            "lat": 26.4712,
            "lng": 49.7978,
            "flight_hours": 5
        },
        "last_mile_km": 28.0
    },
    {
        "id": "dest_doha",
        "name": "Hamad Port / Doha, Katar",
        "country": "Katar",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 25.2854,
        "lng": 51.5310,
        "entry_port": {
            "name": "Port of Hamad (Katar Yeni Derin Deniz Limanı)",
            "lat": 25.0200,
            "lng": 51.6100,
            "nautical_miles_from_mersin": 3500,
            "sea_transit_days": 14
        },
        "entry_airport": {
            "name": "Hamad International Cargo Hub (DOH - Qatar Airways Cargo)",
            "lat": 25.2731,
            "lng": 51.6081,
            "flight_hours": 5
        },
        "last_mile_km": 24.0
    },
    {
        "id": "dest_salalah",
        "name": "Salalah Limanı, Umman",
        "country": "Umman",
        "region": "Orta Doğu",
        "is_overseas": False,
        "lat": 17.0151,
        "lng": 54.0924,
        "entry_port": {
            "name": "Port of Salalah (APM Terminals - Hint Okyanusu Mega Aktarma)",
            "lat": 16.9400,
            "lng": 54.0000,
            "nautical_miles_from_mersin": 2600,
            "sea_transit_days": 10
        },
        "entry_airport": {
            "name": "Salalah International Cargo (SLL)",
            "lat": 17.0387,
            "lng": 54.0914,
            "flight_hours": 6
        },
        "last_mile_km": 20.0
    },

    # =========================================================================
    # 8. OKYANUSYA (AVUSTRALYA & YENİ ZELANDA) - Kesintisiz karayolu YOK, CVRP'de Reddedilir!
    # =========================================================================
    {
        "id": "dest_melbourne",
        "name": "Melbourne (Victoria), Avustralya",
        "country": "Avustralya",
        "region": "Okyanusya",
        "is_overseas": True,
        "lat": -37.8136,
        "lng": 144.9631,
        "entry_port": {
            "name": "Port of Melbourne (Avustralya'nın En Büyük Konteyner Limanı)",
            "lat": -37.8488,
            "lng": 144.9189,
            "nautical_miles_from_mersin": 7250,
            "sea_transit_days": 26
        },
        "entry_airport": {
            "name": "Melbourne Airport Cargo Terminal (MEL)",
            "lat": -37.6690,
            "lng": 144.8410,
            "flight_hours": 19
        },
        "last_mile_km": 32.0
    },
    {
        "id": "dest_sydney",
        "name": "Sydney (New South Wales), Avustralya",
        "country": "Avustralya",
        "region": "Okyanusya",
        "is_overseas": True,
        "lat": -33.8688,
        "lng": 151.2093,
        "entry_port": {
            "name": "Port Botany (Sydney Container Terminal)",
            "lat": -33.9786,
            "lng": 151.2156,
            "nautical_miles_from_mersin": 7600,
            "sea_transit_days": 28
        },
        "entry_airport": {
            "name": "Sydney Kingsford Smith Cargo (SYD)",
            "lat": -33.9461,
            "lng": 151.1772,
            "flight_hours": 20
        },
        "last_mile_km": 28.0
    },
    {
        "id": "dest_brisbane",
        "name": "Brisbane (Queensland), Avustralya",
        "country": "Avustralya",
        "region": "Okyanusya",
        "is_overseas": True,
        "lat": -27.4698,
        "lng": 153.0251,
        "entry_port": {
            "name": "Port of Brisbane (Fisherman Islands Container Terminal)",
            "lat": -27.3750,
            "lng": 153.1700,
            "nautical_miles_from_mersin": 7800,
            "sea_transit_days": 29
        },
        "entry_airport": {
            "name": "Brisbane Airport Cargo (BNE)",
            "lat": -27.3842,
            "lng": 153.1175,
            "flight_hours": 20
        },
        "last_mile_km": 26.0
    },
    {
        "id": "dest_auckland",
        "name": "Auckland, Yeni Zelanda",
        "country": "Yeni Zelanda",
        "region": "Okyanusya",
        "is_overseas": True,
        "lat": -36.8485,
        "lng": 174.7633,
        "entry_port": {
            "name": "Ports of Auckland (Waitemata Harbour)",
            "lat": -36.8450,
            "lng": 174.7800,
            "nautical_miles_from_mersin": 8600,
            "sea_transit_days": 32
        },
        "entry_airport": {
            "name": "Auckland International Cargo (AKL)",
            "lat": -37.0082,
            "lng": 174.7850,
            "flight_hours": 22
        },
        "last_mile_km": 25.0
    }
]

# Emisyon Katsayıları (g CO2 / ton-km - EN 16258 Standardı)
EMISSION_FACTORS = {
    "road_truck": 62.0,
    "road_chassis": 58.0,
    "sea_container": 14.0,
    "sea_roro": 16.0,
    "rail_intermodal": 22.0,
    "air_cargo": 520.0
}

# Navlun / Taşıma Maliyet Katsayıları (TL / ton-km yaklaşık)
COST_FACTORS = {
    "road": 2.85,
    "road_chassis": 2.65,
    "sea": 0.45,
    "rail": 1.15,
    "air": 22.00
}
