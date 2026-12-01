// OptiRoute AI - Frontend Motoru (Yeşil Lojistik & 3 Bacaklı Küresel Multimodal Zincir)

let map;
let locations = [];
let markers = [];
let routeLayers = [];
let hubMarkers = [];
let clickMode = 'delivery';
let optMode = 'cvrp';
let sampleLocations = [];
let globalDestinations = [];
let domesticHubs = null;
let equipmentSpecs = null;
let hubsVisible = false;
let lastOptimizationData = null;

document.addEventListener("DOMContentLoaded", () => {
    initMap();
    fetchInitialData();
    setupEventListeners();
});

// 1. Harita Kurulumu (API Key İstemeyen Güvenilir Esri & OSM Katmanları)
function initMap() {
    const defaultCenter = [39.9725, 32.7483];
    map = L.map('map', { zoomControl: true }).setView(defaultCenter, 11);

    const esriStreet = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
        maxZoom: 19,
        attribution: 'Tiles &copy; Esri &mdash; Karayolu ve Şehir Haritası'
    });

    const osmFr = L.tileLayer('https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png', {
        maxZoom: 19,
        subdomains: 'abc',
        attribution: '&copy; OpenStreetMap Katkıda Bulunanlar'
    });

    const esriSat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        maxZoom: 19,
        attribution: 'Tiles &copy; Esri &mdash; Uydu Görüntüsü'
    });

    esriStreet.addTo(map);

    L.control.layers({
        "🗺️ Esri Karayolu Haritası (Net)": esriStreet,
        "📌 OpenStreetMap (Sokak)": osmFr,
        "🛰️ Gerçek Uydu Görünümü": esriSat
    }, null, { position: 'topleft' }).addTo(map);

    map.on('click', handleMapClick);
}

// 2. Başlangıç Verilerini API'den Al
async function fetchInitialData() {
    try {
        const response = await fetch('/api/sample-data');
        const data = await response.json();
        if (data.success) {
            sampleLocations = data.locations;
            globalDestinations = data.global_destinations;
            domesticHubs = data.domestic_hubs;
            populateVehicles(data.vehicles);
            populateGlobalDestinations(data.global_destinations);
        }

        const specsRes = await fetch('/api/equipment-specs');
        const specsData = await specsRes.json();
        if (specsData.success) {
            equipmentSpecs = specsData.data;
        }

        updateChargeableWeightPreview();
    } catch (err) {
        console.error("Veri yüklenirken hata:", err);
    }
}

function populateVehicles(vehicles) {
    const select = document.getElementById("vehicleSelect");
    select.innerHTML = "";
    vehicles.forEach(v => {
        const opt = document.createElement("option");
        opt.value = v.id;
        opt.textContent = `${v.name} (Azami: ${v.max_weight_kg / 1000} Ton, ${v.max_volume_m3} m³)`;
        select.appendChild(opt);
    });
}

function populateGlobalDestinations(destinations) {
    const select = document.getElementById("globalDestinationSelect");
    if (!select || !Array.isArray(destinations) || destinations.length === 0) return;

    const prevVal = select.value;
    select.innerHTML = "";

    const byRegion = {};
    destinations.forEach(d => {
        const reg = d.region || "Diğer Bölgeler";
        if (!byRegion[reg]) byRegion[reg] = [];
        byRegion[reg].push(d);
    });

    Object.entries(byRegion).forEach(([region, items]) => {
        const group = document.createElement("optgroup");
        group.label = region;
        items.forEach(d => {
            const opt = document.createElement("option");
            opt.value = d.id;
            opt.textContent = `${d.name}`;
            group.appendChild(opt);
        });
        select.appendChild(group);
    });

    if (prevVal && destinations.some(d => d.id === prevVal)) {
        select.value = prevVal;
    }
}

// 3. Etkinlik Dinleyicileri
function setupEventListeners() {
    const tabFleetBtn = document.getElementById("tabFleetBtn");
    const tabMultimodalBtn = document.getElementById("tabMultimodalBtn");
    const tabPortfolioBtn = document.getElementById("tabPortfolioBtn");

    const fleetTabContent = document.getElementById("fleetTabContent");
    const multimodalTabContent = document.getElementById("multimodalTabContent");
    const portfolioTabContent = document.getElementById("portfolioTabContent");

    function deactivateAllTabs() {
        tabFleetBtn.classList.remove("active");
        tabMultimodalBtn.classList.remove("active");
        tabPortfolioBtn.classList.remove("active");
        fleetTabContent.style.display = "none";
        multimodalTabContent.style.display = "none";
        portfolioTabContent.style.display = "none";
    }

    tabFleetBtn.addEventListener("click", () => {
        deactivateAllTabs();
        tabFleetBtn.classList.add("active");
        fleetTabContent.style.display = "flex";
        map.flyTo([39.9725, 32.7483], 11);
    });

    tabMultimodalBtn.addEventListener("click", () => {
        deactivateAllTabs();
        tabMultimodalBtn.classList.add("active");
        multimodalTabContent.style.display = "flex";
        map.flyTo([10.0, 80.0], 3); // Küresel perspektif
    });

    tabPortfolioBtn.addEventListener("click", () => {
        deactivateAllTabs();
        tabPortfolioBtn.classList.add("active");
        portfolioTabContent.style.display = "flex";
    });

    // Filo Optimizasyon Modu
    const optModeCvrp = document.getElementById("optModeCvrp");
    const optModeSingle = document.getElementById("optModeSingle");
    const singleVehicleGroup = document.getElementById("singleVehicleGroup");

    optModeCvrp.addEventListener("click", () => {
        optMode = 'cvrp';
        optModeCvrp.classList.add("active");
        optModeSingle.classList.remove("active");
        singleVehicleGroup.style.display = "none";
        document.getElementById("optimizeBtn").innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i> Filo Rotasını Optimize Et (CVRP)`;
    });

    optModeSingle.addEventListener("click", () => {
        optMode = 'single';
        optModeSingle.classList.add("active");
        optModeCvrp.classList.remove("active");
        singleVehicleGroup.style.display = "block";
        document.getElementById("optimizeBtn").innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i> Tek Araç Rotasını Optimize Et (TSP)`;
    });

    // Durak Ekleme
    const modeDepotBtn = document.getElementById("modeDepotBtn");
    const modeDeliveryBtn = document.getElementById("modeDeliveryBtn");
    const mapHelpText = document.getElementById("mapHelpText");

    modeDepotBtn.addEventListener("click", () => {
        clickMode = 'depot';
        modeDepotBtn.classList.add("active");
        modeDeliveryBtn.classList.remove("active");
        mapHelpText.textContent = "Haritaya tıklayarak Ana Depo konumunu seçin.";
    });

    modeDeliveryBtn.addEventListener("click", () => {
        clickMode = 'delivery';
        modeDeliveryBtn.classList.add("active");
        modeDepotBtn.classList.remove("active");
        mapHelpText.textContent = "Haritada teslimat noktası eklemek için istediğiniz yere tıklayın.";
    });

    document.getElementById("loadSampleBtn").addEventListener("click", loadSampleScenario);
    document.getElementById("clearAllBtn").addEventListener("click", clearAll);
    document.getElementById("optimizeBtn").addEventListener("click", runOptimization);

    // Canlı Ücretlendirilebilir Ağırlık Güncellemesi
    document.getElementById("multiGrossWeight").addEventListener("input", updateChargeableWeightPreview);
    document.getElementById("multiVolume").addEventListener("input", updateChargeableWeightPreview);
    document.getElementById("transportModeSelect").addEventListener("change", updateChargeableWeightPreview);

    // 3 Bacaklı Zincir Hesaplama
    document.getElementById("calculate3LegBtn").addEventListener("click", run3LegCalculation);
    document.getElementById("toggleHubsBtn").addEventListener("click", toggleDomesticHubs);

    // Sevk Manifestosu
    document.getElementById("openManifestBtn").addEventListener("click", generateManifest);
    document.getElementById("closeManifestBtn").addEventListener("click", () => {
        document.getElementById("manifestModal").style.display = "none";
    });
}

// Canlı Ücretlendirilebilir Ağırlık Önizleme (equipment_specs kuralları)
function updateChargeableWeightPreview() {
    const gross = parseFloat(document.getElementById("multiGrossWeight").value) || 24000;
    const vol = parseFloat(document.getElementById("multiVolume").value) || 75;
    const mode = document.getElementById("transportModeSelect").value;

    let ratio = 1000;
    let modeName = "Denizyolu (W/M)";
    if (mode === "air_freight") {
        ratio = 167;
        modeName = "Havayolu (IATA)";
    } else if (mode === "pure_road") {
        ratio = 333;
        modeName = "Karayolu (FTL/LTL)";
    }

    const volWeight = vol * ratio;
    const chargeable = Math.max(gross, volWeight);
    const isVol = volWeight > gross;

    document.getElementById("cwDetailsText").innerHTML = `
        Brüt Ağırlık: <b>${gross.toLocaleString()} kg</b> | Hacim: <b>${vol} m³</b><br>
        Hacimsel Ağırlık (${modeName} - 1m³=${ratio}kg): <b>${volWeight.toLocaleString()} kg</b><br>
        Hesaba Esas Ağırlık: <span style="color:#34d399; font-weight:700; font-size:0.85rem;">${chargeable.toLocaleString()} kg (${(chargeable/1000).toFixed(1)} Ton)</span> 
        ${isVol ? '<span class="badge-source" style="font-size:0.65rem;">Hacimsel Esas Alındı</span>' : '<span class="badge-source" style="font-size:0.65rem;">Brüt Esas Alındı</span>'}
    `;
}

// 4. Haritaya Tıklama İşlemi
function handleMapClick(e) {
    const { lat, lng } = e.latlng;

    if (clickMode === 'depot') {
        locations = locations.filter(loc => loc.type !== 'depot');
        const depot = {
            id: 'depot_' + Date.now(),
            name: `Özel Depo (${lat.toFixed(3)}, ${lng.toFixed(3)})`,
            lat: lat,
            lng: lng,
            type: 'depot',
            cargo: null
        };
        locations.unshift(depot);
    } else {
        const selectedCargoType = document.getElementById("newCargoType").value;
        const count = locations.filter(l => l.type === 'delivery').length + 1;

        let weight = Math.floor(Math.random() * 3000) + 1500;
        let volume = Math.floor(Math.random() * 10) + 5;
        let priority = "Normal";

        if (selectedCargoType.includes("Soğuk")) {
            priority = "Kritik (Isı Kontrollü)";
            weight = Math.floor(Math.random() * 4000) + 2000;
        } else if (selectedCargoType.includes("Ağır")) {
            weight = Math.floor(Math.random() * 7000) + 6000;
            volume = Math.floor(Math.random() * 15) + 15;
        } else if (selectedCargoType.includes("Hassas")) {
            priority = "Yüksek (Sarsıntı Korumalı)";
            weight = Math.floor(Math.random() * 1500) + 800;
        }

        const delivery = {
            id: 'loc_' + Date.now(),
            name: `Teslimat Durağı #${count}`,
            lat: lat,
            lng: lng,
            type: 'delivery',
            cargo: {
                type: selectedCargoType,
                weight_kg: weight,
                volume_m3: volume,
                priority: priority
            }
        };
        locations.push(delivery);
    }

    renderMapMarkers();
    updateStopsUI();
}

function renderMapMarkers() {
    markers.forEach(m => map.removeLayer(m));
    markers = [];

    locations.forEach((loc, index) => {
        const isDepot = loc.type === 'depot';
        const iconHtml = `<div class="custom-pin ${isDepot ? 'pin-depot' : 'pin-delivery'}">${isDepot ? '<i class="fa-solid fa-warehouse"></i>' : index}</div>`;

        const customIcon = L.divIcon({
            html: iconHtml,
            className: '',
            iconSize: [32, 32],
            iconAnchor: [16, 16]
        });

        const marker = L.marker([loc.lat, loc.lng], { icon: customIcon }).addTo(map);
        marker.bindPopup(`<strong>${loc.name}</strong><br>${loc.cargo ? loc.cargo.type+' · '+loc.cargo.weight_kg.toLocaleString()+' kg' : 'Merkez Depo'}`);
        markers.push(marker);
    });
}

function updateStopsUI() {
    const list = document.getElementById("stopsList");
    const countBadge = document.getElementById("stopCount");
    countBadge.textContent = locations.length;

    if (locations.length === 0) {
        list.innerHTML = `<li class="empty-state">Henüz durak eklenmedi. Haritaya tıklayın veya örnek veriyi yükleyin.</li>`;
        return;
    }

    list.innerHTML = "";
    locations.forEach((loc, idx) => {
        const isDepot = loc.type === 'depot';
        const li = document.createElement("li");
        li.className = `stop-item ${isDepot ? 'depot-stop' : ''}`;
        const cargoInfo = loc.cargo ? `${loc.cargo.type} · ${loc.cargo.weight_kg.toLocaleString()} kg` : 'Merkez Çıkış Noktası';

        li.innerHTML = `
            <div class="stop-info">
                <span class="stop-title">${isDepot ? '<i class="fa-solid fa-warehouse"></i> ' : idx + '. '}${loc.name}</span>
                <span class="stop-meta">${cargoInfo}</span>
            </div>
            <button class="remove-stop-btn" onclick="removeLocation(${idx})" title="Durağı Kaldır">
                <i class="fa-solid fa-xmark"></i>
            </button>
        `;
        list.appendChild(li);
    });
}

window.removeLocation = function(index) {
    locations.splice(index, 1);
    clearRouteLayers();
    document.getElementById("resultsSection").style.display = "none";
    renderMapMarkers();
    updateStopsUI();
};

function loadSampleScenario() {
    if (!sampleLocations || sampleLocations.length === 0) return;
    locations = JSON.parse(JSON.stringify(sampleLocations));
    clearRouteLayers();
    document.getElementById("resultsSection").style.display = "none";
    renderMapMarkers();
    updateStopsUI();
    const group = new L.featureGroup(markers);
    map.fitBounds(group.getBounds().pad(0.15));
}

function clearAll() {
    locations = [];
    clearRouteLayers();
    document.getElementById("resultsSection").style.display = "none";
    renderMapMarkers();
    updateStopsUI();
}

function clearRouteLayers() {
    routeLayers.forEach(l => map.removeLayer(l));
    routeLayers = [];
}

// 5. Filo Optimizasyonunu Çalıştır (Şehir İçi / CVRP)
async function runOptimization() {
    if (locations.length < 2) return alert("En az 1 Depo ve 1 Teslimat Noktası seçmelisiniz!");
    if (!locations.some(l => l.type === 'depot')) return alert("Lütfen en az bir DEPO belirleyin!");

    const optimizeBtn = document.getElementById("optimizeBtn");
    const originalText = optimizeBtn.innerHTML;
    optimizeBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Hesaplanıyor...`;
    optimizeBtn.disabled = true;

    const alertBox = document.getElementById("cvrpOverseasAlert");
    if (alertBox) alertBox.style.display = "none";

    try {
        const response = await fetch('/api/optimize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                locations: locations,
                vehicle_id: document.getElementById("vehicleSelect").value,
                roundtrip: document.getElementById("roundtripToggle").checked,
                mode: optMode
            })
        });

        const data = await response.json();
        if (!data.success) {
            if (data.error_type === "OVERSEAS_REJECTED" && alertBox) {
                document.getElementById("resultsSection").style.display = "none";
                document.getElementById("cvrpOverseasMsg").innerHTML =
                    `<strong><i class="fa-solid fa-ban"></i> Kesintisiz Karayolu Bağlantısı Yok:</strong><br>${data.error}`;
                alertBox.style.display = "block";

                const transferBtn = document.getElementById("transferToMultimodalBtn");
                if (transferBtn) {
                    transferBtn.onclick = () => {
                        const stopName = ((data.overseas_stop && data.overseas_stop.name) || "").toLowerCase();
                        const sel = document.getElementById("globalDestinationSelect");
                        if (sel && Array.isArray(globalDestinations)) {
                            const matched = globalDestinations.find(d => {
                                const mainCity = (d.name || "").split(",")[0].split("(")[0].trim().toLowerCase();
                                return (mainCity && stopName.includes(mainCity)) ||
                                    stopName.includes((d.country || "").toLowerCase()) ||
                                    (d.name || "").toLowerCase().includes(stopName);
                            });
                            if (matched) sel.value = matched.id;
                        }
                        const multiTabBtn = document.getElementById("tabMultimodalBtn");
                        if (multiTabBtn) multiTabBtn.click();
                        if (typeof run3LegCalculation === "function") run3LegCalculation();
                    };
                }
                return;
            }
            return alert("Hata: " + data.error);
        }

        lastOptimizationData = data;
        clearRouteLayers();

        if (data.mode === "cvrp") {
            displayCvrpResults(data);
        } else {
            displaySingleResults(data);
        }
    } catch (err) {
        alert("Optimizasyon servisine erişilemedi: " + err.message);
    } finally {
        optimizeBtn.innerHTML = originalText;
        optimizeBtn.disabled = false;
    }
}

function displayCvrpResults(data) {
    const summary = data.summary;
    const fleetRoutes = data.fleet_routes;

    document.getElementById("resultsSection").style.display = "block";
    document.getElementById("metricVehicles").textContent = `${summary.vehicles_dispatched} Araç`;
    document.getElementById("metricDistance").textContent = `${summary.total_distance_km} km`;
    document.getElementById("metricFuel").textContent = `${summary.total_fuel_liters} L`;
    document.getElementById("metricCargo").textContent = `${summary.total_weight_kg.toLocaleString()} kg`;

    const fleetContainer = document.getElementById("fleetCardsContainer");
    fleetContainer.innerHTML = "";

    const allBounds = [];
    fleetRoutes.forEach((route, idx) => {
        const card = document.createElement("div");
        card.className = "fleet-card";
        card.style.borderLeftColor = route.color;

        let badges = "";
        if (route.has_frigo) badges += `<span class="cargo-tag frigo"><i class="fa-solid fa-snowflake"></i> Frigorifik Dorse</span>`;
        if (route.has_heavy) badges += `<span class="cargo-tag heavy"><i class="fa-solid fa-truck-front"></i> Ağır Yük / Şasi</span>`;

        card.innerHTML = `
            <div class="fleet-card-header">
                <span class="fleet-vehicle-name" style="color:${route.color}"><i class="fa-solid fa-truck"></i> Görev ${idx + 1}: ${route.vehicle.name}</span>
                <div>${badges}</div>
            </div>
            <div class="fleet-card-metrics">${route.distance_km} km · ${route.duration_hours} sa · ${route.fuel_liters} L Yakıt</div>
            <div class="capacity-bars">
                <div class="bar-row"><span class="bar-label">Tonaj:</span><div class="bar-track"><div class="bar-fill ${route.weight_utilization_pct>90?'danger':'normal'}" style="width:${Math.min(route.weight_utilization_pct,100)}%;"></div></div><span class="bar-pct">${route.weight_utilization_pct}%</span></div>
            </div>
        `;
        fleetContainer.appendChild(card);

        if (route.geojson) {
            const layer = L.geoJSON(route.geojson, { style: { color: route.color, weight: 5, opacity: 0.85 } }).addTo(map);
            routeLayers.push(layer);
            allBounds.push(layer.getBounds());
        }
    });

    if (allBounds.length > 0) {
        let merged = allBounds[0];
        for (let b of allBounds) { merged = merged.extend(b); }
        map.fitBounds(merged.pad(0.1));
    }
}

function displaySingleResults(data) {
    const summary = data.summary;
    document.getElementById("resultsSection").style.display = "block";
    document.getElementById("fleetCardsContainer").innerHTML = "";

    document.getElementById("metricVehicles").textContent = `1 Araç`;
    document.getElementById("metricDistance").textContent = `${summary.total_distance_km} km`;
    document.getElementById("metricFuel").textContent = `${summary.estimated_fuel_liters} L`;
    document.getElementById("metricCargo").textContent = `${summary.total_weight_kg.toLocaleString()} kg`;

    if (data.geojson) {
        const layer = L.geoJSON(data.geojson, { style: { color: '#10b981', weight: 5, opacity: 0.85 } }).addTo(map);
        routeLayers.push(layer);
        map.fitBounds(layer.getBounds().pad(0.1));
    }
}

// -------------------------------------------------------------
// 6. 3 BAKAKLI KÜRESEL MULTIMODAL ZİNCİR MOTORU
// -------------------------------------------------------------

async function run3LegCalculation() {
    const destId = document.getElementById("globalDestinationSelect").value;
    const mode = document.getElementById("transportModeSelect").value;
    const weight = parseFloat(document.getElementById("multiGrossWeight").value) || 24000;
    const volume = parseFloat(document.getElementById("multiVolume").value) || 75;

    const rejectionAlert = document.getElementById("roadRejectionAlert");
    const resultsSection = document.getElementById("threeLegResultsSection");

    // KURAL: Kesintisiz karayolu yoksa ve sadece karayolu seçildiyse SİSTEM REDDEDER!
    const destObj = globalDestinations.find(d => d.id === destId);
    if (destObj && destObj.is_overseas && mode === "pure_road") {
        rejectionAlert.style.display = "flex";
        resultsSection.style.display = "none";
        document.getElementById("rejectionReasonText").textContent = 
            `Ankara ile ${destObj.name} arasında kesintisiz karayolu bağlantısı bulunmamaktadır (Okyanus / Denizaşırı Geçiş). Karayolu tek başına kullanılamaz! Lütfen 'Multimodal Konteyner' veya 'Multimodal Hava Kargo' seçin.`;
        return;
    }

    rejectionAlert.style.display = "none";

    const btn = document.getElementById("calculate3LegBtn");
    const originalText = btn.innerHTML;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Zincir Hesaplanıyor...`;
    btn.disabled = true;

    try {
        const res = await fetch('/api/multimodal-compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin: { name: "OSTİM Lojistik Merkezi (Ankara)", lat: 39.9725, lng: 32.7483 },
                destination_id: destId,
                weight_kg: weight,
                volume_m3: volume,
                preferred_mode: mode
            })
        });

        const data = await res.json();
        if (!data.success) return alert("Hata: " + data.error);

        display3LegResults(data, mode);
    } catch (err) {
        alert("Bağlantı hatası: " + err.message);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function display3LegResults(data, mode) {
    const resultsSection = document.getElementById("threeLegResultsSection");
    resultsSection.style.display = "block";

    const chain = mode === "air_freight" ? data.chains.air_multimodal : data.chains.sea_multimodal;
    const sust = data.sustainability;

    document.getElementById("threeLegTreeMessage").textContent = sust.message;

    const list = document.getElementById("threeLegCardsList");
    list.innerHTML = "";

    clearRouteLayers();

    const legColors = ["#3b82f6", "#10b981", "#f59e0b"];
    const allPoints = [];

    chain.legs.forEach((leg, idx) => {
        const color = legColors[idx % legColors.length];

        const card = document.createElement("div");
        card.className = "chain-leg-card";
        card.style.borderLeft = `4px solid ${color}`;

        card.innerHTML = `
            <div class="chain-leg-header">
                <span class="leg-title"><i class="fa-solid ${leg.icon}" style="color:${color}"></i> ${leg.leg_number}. Bacak: ${leg.name}</span>
                <span class="leg-badge" style="background:${color}22; color:${color};">${leg.mode}</span>
            </div>
            <div class="leg-node-line">
                <i class="fa-solid fa-location-dot" style="color:#ef4444;"></i> <b>${leg.from_node}</b> 
                <i class="fa-solid fa-arrow-right-long" style="color:#86efac;"></i> 
                <i class="fa-solid fa-location-crosshairs" style="color:#10b981;"></i> <b>${leg.to_node}</b>
            </div>
            <div class="equipment-tag"><i class="fa-solid fa-trailer"></i> Atanan Ekipman: ${leg.equipment}</div>
            <p style="font-size:0.7rem; color:#86efac; margin-bottom:6px;"><i>${leg.equipment_note}</i></p>
            <div class="corridor-details-grid">
                <div>Mesafe: <b>${leg.distance_km.toLocaleString()} km ${leg.distance_nautical_miles ? '('+leg.distance_nautical_miles.toLocaleString()+' NM)':''}</b></div>
                <div>Transit Süre: <b>${leg.duration_days ? leg.duration_days+' Gün' : leg.duration_hours+' Saat'}</b></div>
                <div>Bacak Maliyeti: <b>${leg.cost_tl.toLocaleString()} TL</b></div>
                <div>CO2 Salınımı: <b>${leg.co2_kg.toLocaleString()} kg</b></div>
            </div>
        `;
        list.appendChild(card);

        // Haritada Bacak Çizimi
        const polyline = L.polyline([leg.from_coord, leg.to_coord], {
            color: color,
            weight: 5,
            dashArray: idx === 1 ? '10, 10' : null, // Ana denizyolu/havayolu kesikli çizgi
            opacity: 0.9
        }).addTo(map);

        polyline.bindPopup(`<b>${leg.name}</b><br>Ekipman: ${leg.equipment}<br>Mesafe: ${leg.distance_km} km`);
        routeLayers.push(polyline);

        allPoints.push(leg.from_coord);
        allPoints.push(leg.to_coord);
    });

    if (allPoints.length > 0) {
        map.fitBounds(L.latLngBounds(allPoints).pad(0.2));
    }
}

// Liman ve Havalimanlarını Haritada Göster
function toggleDomesticHubs() {
    if (!domesticHubs) return;

    if (hubsVisible) {
        hubMarkers.forEach(m => map.removeLayer(m));
        hubMarkers = [];
        hubsVisible = false;
        document.getElementById("toggleHubsBtn").innerHTML = `<i class="fa-solid fa-globe"></i> Liman & Havalimanlarını Haritada Göster`;
        return;
    }

    domesticHubs.ports.forEach(p => {
        const pin = L.divIcon({ html: `<div class="custom-pin pin-port"><i class="fa-solid fa-anchor"></i></div>`, iconSize:[32,32], iconAnchor:[16,16] });
        const m = L.marker([p.lat, p.lng], { icon: pin }).addTo(map);
        m.bindPopup(`<b>⚓ ${p.name}</b><br><small>${p.role} · ${p.city}</small>`);
        hubMarkers.push(m);
    });

    domesticHubs.airports.forEach(a => {
        const pin = L.divIcon({ html: `<div class="custom-pin pin-air"><i class="fa-solid fa-plane"></i></div>`, iconSize:[32,32], iconAnchor:[16,16] });
        const m = L.marker([a.lat, a.lng], { icon: pin }).addTo(map);
        m.bindPopup(`<b>✈️ ${a.name}</b><br><small>${a.role} · ${a.city}</small>`);
        hubMarkers.push(m);
    });

    hubsVisible = true;
    document.getElementById("toggleHubsBtn").innerHTML = `<i class="fa-solid fa-eye-slash"></i> Liman & Havalimanlarını Gizle`;
    map.flyTo([38.0, 35.0], 6);
}

// Sevk Manifestosu Üretici
function generateManifest() {
    if (!lastOptimizationData) return alert("Lütfen önce rotayı optimize edin!");

    const docNo = "MAN-" + new Date().getFullYear() + "-" + Math.floor(1000 + Math.random() * 9000);
    document.getElementById("manifestDocNo").textContent = docNo;
    document.getElementById("manifestDate").textContent = new Date().toLocaleString('tr-TR');

    const summary = lastOptimizationData.summary;
    document.getElementById("mTotalDist").textContent = `${summary.total_distance_km} km`;
    document.getElementById("mTotalWeight").textContent = `${summary.total_weight_kg.toLocaleString()} kg`;

    const container = document.getElementById("manifestVehiclesContainer");
    container.innerHTML = "";

    if (lastOptimizationData.mode === "cvrp") {
        document.getElementById("mFleetCount").textContent = `${lastOptimizationData.fleet_routes.length} Araç`;
        lastOptimizationData.fleet_routes.forEach((route, vIdx) => {
            const vBlock = document.createElement("div");
            vBlock.className = "manifest-vehicle-block";

            let rowsHtml = "";
            route.stops.forEach((stop, sIdx) => {
                const isDepot = stop.type === 'depot';
                const c = stop.cargo || {};
                rowsHtml += `
                    <tr>
                        <td><b>${sIdx + 1}</b></td>
                        <td>${stop.name}</td>
                        <td>${isDepot ? 'Merkez Depo' : (c.type || 'Kuru Yük')}</td>
                        <td>${isDepot ? '-' : `${c.weight_kg ? c.weight_kg.toLocaleString() : 0} kg`}</td>
                        <td>${isDepot ? '-' : `${c.volume_m3 || 0} m³`}</td>
                        <td>${isDepot ? 'Başlangıç' : `+${(sIdx * 25)} dk`}</td>
                        <td><div style="width:100px; height:18px; border-bottom:1px solid #94a3b8;"></div></td>
                    </tr>
                `;
            });

            vBlock.innerHTML = `
                <div class="manifest-v-header">
                    <span><i class="fa-solid fa-truck"></i> ARAÇ #${vIdx + 1}: ${route.vehicle.name} (06 OST ${100 + vIdx})</span>
                    <span>Mesafe: ${route.distance_km} km | Doluluk: %${route.weight_utilization_pct}</span>
                </div>
                <table class="manifest-table">
                    <thead><tr><th>Sıra</th><th>Teslimat Durağı</th><th>Yük Cinsi</th><th>Ağırlık</th><th>Hacim</th><th>ETA</th><th>Alıcı İmzası</th></tr></thead>
                    <tbody>${rowsHtml}</tbody>
                </table>
            `;
            container.appendChild(vBlock);
        });
    }

    document.getElementById("manifestModal").style.display = "flex";
}
