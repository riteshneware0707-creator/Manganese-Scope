import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import 'leaflet.heat';
import { Layers, Target, Expand, Info, Compass, ShieldCheck, MapPin } from 'lucide-react';
import { api } from '../api/client';
import StatsCard from '../components/StatsCard';

// Center of India roughly between all 5 mining belts
const INDIA_CENTER = [22.0, 80.0];
const INDIA_ZOOM = 5;

// State name mapping from zone name heuristics (fallback if region not in data)
const STATE_BY_GEOLOGY = {
  odisha: 'Odisha',
  jharkhand: 'Jharkhand',
  karnataka: 'Karnataka',
  chhattisgarh: 'Chhattisgarh',
  rajasthan: 'Rajasthan',
};

// Derive state from zone name
function getStateFromZone(zone) {
  // Use a name heuristic — most zone names are unique to their belt
  const odishaNames = ['Joda', 'Barbil', 'Koira', 'Gurundia', 'Bamebari', 'Jajang', 'Romapahari', 'Kasia', 'Katamati', 'Thakurani', 'Nuagaon', 'Bolani', 'Banspani', 'Guali', 'Deojhar', 'Tiringpahar', 'Unchabali', 'Khandbandh', 'Palasapanga', 'Jhumpura'];
  const jhNames = ['Jharia', 'Hazaribagh', 'Giridih', 'Singhbhum', 'Tundi', 'Topchanchi', 'Bagodar', 'Chandrapura', 'Koderma', 'Itarhi'];
  const kaNames = ['Sandur', 'Bellary', 'Hospet', 'Donimalai', 'Anantapur', 'Kudligi', 'Raichur', 'Hagaribommanahalli', 'Siruguppa'];
  const cgNames = ['Balaghat', 'Rajnandgaon', 'Chhindwara', 'Katangi', 'Laheri', 'Nagpur Border', 'Kawardha', 'Bamra'];
  const rjNames = ['Khetri', 'Udaipur', 'Rajsamand', 'Bhilwara', 'Chittorgarh', 'Jhunjhunu', 'Nagaur'];

  const name = zone.name || '';
  if (odishaNames.some(n => name.includes(n))) return 'Odisha';
  if (jhNames.some(n => name.includes(n))) return 'Jharkhand';
  if (kaNames.some(n => name.includes(n))) return 'Karnataka';
  if (cgNames.some(n => name.includes(n))) return 'Chhattisgarh';
  if (rjNames.some(n => name.includes(n))) return 'Rajasthan';
  return 'Unknown';
}

function HeatmapLayer({ data, zoom }) {
  const map = useMap();
  useEffect(() => {
    if (!data || data.length === 0) return;
    const heatData = data.map(pt => [
      pt.latitude ?? pt.lat,
      pt.longitude ?? pt.lon,
      pt.probability ?? 0.5
    ]);
    let heatLayer = null;
    const addHeatLayer = () => {
      try {
        map.invalidateSize();
        // Scale radius/blur based on zoom — smaller at country level, larger when zoomed in
        const currentZoom = map.getZoom();
        const radius = currentZoom <= 6 ? 18 : currentZoom <= 8 ? 24 : 28;
        const blur = currentZoom <= 6 ? 12 : currentZoom <= 8 ? 15 : 18;
        heatLayer = L.heatLayer(heatData, {
          radius,
          blur,
          maxZoom: 12,
          gradient: { 0.3: '#3b82f6', 0.5: '#06b6d4', 0.7: '#10b981', 0.85: '#f59e0b', 1.0: '#ef4444' }
        }).addTo(map);
      } catch (e) {
        console.warn('HeatmapLayer: deferred retry after map ready', e);
        setTimeout(addHeatLayer, 500);
      }
    };
    if (map._loaded) {
      addHeatLayer();
    } else {
      map.whenReady(addHeatLayer);
    }
    return () => {
      if (heatLayer) map.removeLayer(heatLayer);
    };
  }, [map, data]);
  return null;
}

// State boundary labels rendered on the map
function StateLabels() {
  const map = useMap();
  useEffect(() => {
    const labels = [
      { lat: 21.6, lon: 85.45, text: 'ODISHA', color: '#f59e0b' },
      { lat: 23.75, lon: 85.85, text: 'JHARKHAND', color: '#ef4444' },
      { lat: 15.2, lon: 76.55, text: 'KARNATAKA', color: '#3b82f6' },
      { lat: 21.35, lon: 81.6, text: 'CHHATTISGARH', color: '#10b981' },
      { lat: 24.58, lon: 73.68, text: 'RAJASTHAN', color: '#8b5cf6' },
    ];
    const markers = labels.map(l => {
      return L.marker([l.lat, l.lon], {
        icon: L.divIcon({
          className: 'state-label',
          html: `<div style="color:${l.color};font-size:11px;font-weight:700;letter-spacing:1px;text-shadow:0 1px 4px rgba(0,0,0,0.9);white-space:nowrap;pointer-events:none;opacity:0.85;">${l.text}</div>`,
          iconSize: [0, 0],
          iconAnchor: [0, -8],
        })
      }).addTo(map);
    });
    return () => { markers.forEach(m => map.removeLayer(m)); };
  }, [map]);
  return null;
}

// Region filter buttons
const REGIONS = [
  { key: 'all', label: 'All India' },
  { key: 'odisha', label: 'Odisha' },
  { key: 'jharkhand', label: 'Jharkhand' },
  { key: 'karnataka', label: 'Karnataka' },
  { key: 'chhattisgarh', label: 'Chhattisgarh' },
  { key: 'rajasthan', label: 'Rajasthan' },
];

// Region center coordinates for fly-to
const REGION_CENTERS = {
  all: { center: INDIA_CENTER, zoom: INDIA_ZOOM },
  odisha: { center: [21.60, 85.45], zoom: 10 },
  jharkhand: { center: [23.73, 85.85], zoom: 10 },
  karnataka: { center: [15.20, 76.55], zoom: 10 },
  chhattisgarh: { center: [21.35, 81.60], zoom: 10 },
  rajasthan: { center: [24.58, 73.68], zoom: 10 },
};

export default function MapView() {
  const [reserves, setReserves] = useState([]);
  const [heatmap, setHeatmap] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedZone, setSelectedZone] = useState(null);
  const [regionFilter, setRegionFilter] = useState('all');
  const [mapInstance, setMapInstance] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [reservesRes, heatRes] = await Promise.all([
          api.reserves.getAll(),
          api.reserves.getHeatmap()
        ]);
        setReserves(reservesRes.data.zones || []);
        setHeatmap(heatRes.data.grid || []);
        if (reservesRes.data.zones && reservesRes.data.zones.length > 0) {
          setSelectedZone(reservesRes.data.zones[0]);
        }
      } catch (err) {
        console.error('Failed to load map data', err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  // Filter reserves by selected region
  const filteredReserves = regionFilter === 'all'
    ? reserves
    : reserves.filter(r => getStateFromZone(r) === regionFilter);

  const totalReserves = reserves.length;
  const highConfidence = reserves.filter(r => r.confidence > 0.85).length;
  const totalTonnage = reserves.reduce((sum, r) => sum + (r.estimated_tonnage_mt || 0), 0).toFixed(1);
  const totalArea = reserves.reduce((sum, r) => sum + (r.area_sq_km || 0), 0).toFixed(1);

  // Count zones per state
  const stateCounts = {};
  reserves.forEach(r => {
    const state = getStateFromZone(r);
    stateCounts[state] = (stateCounts[state] || 0) + 1;
  });

  return (
    <div className="h-full flex flex-col gap-6">
      {/* KPI Top Cards */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-3">
          <StatsCard icon={Layers} label="Total Reserve Zones" value={`${totalReserves} Zones`} trend="up" trendValue={`${totalTonnage} MT Total`} color="amber" />
        </div>
        <div className="col-span-3">
          <StatsCard icon={Target} label="High-Confidence Deposits" value={`${highConfidence} Sites`} trend="up" trendValue=">85% Conf." color="emerald" />
        </div>
        <div className="col-span-3">
          <StatsCard icon={MapPin} label="Mining Regions" value="5 Belts" trend="neutral" trendValue="2,468 km² Total" color="blue" />
        </div>
        <div className="col-span-3">
          <StatsCard icon={Expand} label="States Covered" value={`${Object.keys(stateCounts).length} States`} trend="neutral" trendValue="Odisha · Jharkhand · KA · CG · RJ" color="blue" />
        </div>
      </div>

      {/* Region Filter Bar */}
      <div className="flex items-center gap-2 -mt-2">
        <span className="text-xs text-slate-400 font-medium mr-1">Region:</span>
        {REGIONS.map(r => (
          <button
            key={r.key}
            onClick={() => setRegionFilter(r.key)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              regionFilter === r.key
                ? 'bg-amber-500 text-slate-900 shadow'
                : 'bg-slate-800 text-slate-400 border border-slate-700 hover:bg-slate-700 hover:text-slate-200'
            }`}
          >
            {r.label}
            {r.key !== 'all' && stateCounts[r.key] ? ` (${stateCounts[r.key]})` : ''}
          </button>
        ))}
      </div>

      {/* Main Map + Side Detail Panel */}
      <div className="flex-1 bg-slate-800 rounded-xl border border-slate-700 overflow-hidden relative shadow-lg flex min-h-[520px]">
        <div className="flex-1 relative h-full">
          <MapContainer
            center={INDIA_CENTER}
            zoom={INDIA_ZOOM}
            style={{ height: '100%', width: '100%', minHeight: '520px' }}
            minZoom={4}
            maxBounds={[[-5, 60], [40, 100]]}
          >
            <TileLayer
              url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
              attribution="&copy; Esri World Imagery, USGS, GSI"
            />
            {!loading && heatmap.length > 0 && <HeatmapLayer data={heatmap} />}
            {!loading && <StateLabels />}

            {!loading && filteredReserves.map((zone) => {
              const probColor = zone.mn_probability > 0.85 ? '#ef4444' : (zone.mn_probability > 0.65 ? '#f59e0b' : '#3b82f6');
              const state = getStateFromZone(zone);
              return (
                <CircleMarker
                  key={zone.id}
                  center={[zone.latitude, zone.longitude]}
                  radius={Math.max(5, Math.min(14, zone.estimated_tonnage_mt / 3.5))}
                  pathOptions={{
                    color: probColor,
                    fillColor: probColor,
                    fillOpacity: 0.7,
                    weight: 2
                  }}
                  eventHandlers={{
                    click: () => setSelectedZone(zone)
                  }}
                >
                  <Popup>
                    <div className="p-2 text-slate-900 min-w-[160px]">
                      <h4 className="font-bold text-base mb-0.5 text-slate-900">{zone.name}</h4>
                      <p className="text-[10px] text-slate-500 mb-1.5">{state}, India</p>
                      <div className="text-xs space-y-1">
                        <div><strong className="text-slate-700">Mn Probability:</strong> {(zone.mn_probability * 100).toFixed(1)}%</div>
                        <div><strong className="text-slate-700">Est. Tonnage:</strong> {zone.estimated_tonnage_mt} MT</div>
                        <div><strong className="text-slate-700">Host Rock:</strong> {zone.geology_type} ({zone.rock_type})</div>
                        <div><strong className="text-slate-700">Confidence:</strong> {(zone.confidence * 100).toFixed(1)}%</div>
                      </div>
                    </div>
                  </Popup>
                </CircleMarker>
              );
            })}
          </MapContainer>

          {/* Map Legend */}
          <div className="absolute bottom-4 left-4 z-[1000] bg-slate-900/90 backdrop-blur-md border border-slate-700 rounded-lg p-3 text-xs text-slate-200 space-y-1.5 shadow-xl">
            <div className="font-semibold text-slate-100 flex items-center gap-1.5 mb-1">
              <Compass className="w-3.5 h-3.5 text-amber-500" />
              Manganese Spectral Probability
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-red-500 inline-block"></span>
              <span>Proven / High Probability (&gt;85%)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-amber-500 inline-block"></span>
              <span>Probable / Moderate Anomaly (65-85%)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-blue-500 inline-block"></span>
              <span>Inferred / Reconnaissance (&lt;65%)</span>
            </div>
            <div className="pt-1.5 mt-1 border-t border-slate-700 text-[10px] text-slate-400 space-y-0.5">
              <div className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full border-2 border-amber-500 inline-block"></span>
                <span>Odisha</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full border-2 border-red-500 inline-block"></span>
                <span>Jharkhand</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full border-2 border-blue-500 inline-block"></span>
                <span>Karnataka</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full border-2 border-emerald-500 inline-block"></span>
                <span>Chhattisgarh</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full border-2 border-purple-500 inline-block"></span>
                <span>Rajasthan</span>
              </div>
            </div>
          </div>
        </div>

        {/* Selected Zone Inspector Panel */}
        <div className="w-80 bg-slate-850 border-l border-slate-700 p-5 flex flex-col justify-between overflow-y-auto z-10">
          <div>
            <div className="flex items-center gap-2 text-slate-400 text-xs font-semibold uppercase tracking-wider mb-2">
              <Info className="w-4 h-4 text-amber-500" /> Deposit Details
            </div>
            {selectedZone ? (
              <div className="space-y-4">
                <div>
                  <h3 className="text-xl font-bold text-slate-100">{selectedZone.name}</h3>
                  <p className="text-xs text-slate-400">
                    {getStateFromZone(selectedZone)}, India · Lat: {selectedZone.latitude.toFixed(3)}°N | Lon: {selectedZone.longitude.toFixed(3)}°E
                  </p>
                </div>

                <div className="bg-slate-900/80 rounded-lg p-3 border border-slate-750 space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Mn Probability</span>
                    <span className="font-bold text-amber-400">{(selectedZone.mn_probability * 100).toFixed(1)}%</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-700 rounded-full overflow-hidden">
                    <div className="h-full bg-gradient-to-r from-amber-500 to-red-500" style={{ width: `${selectedZone.mn_probability * 100}%` }}></div>
                  </div>
                  <div className="flex justify-between pt-1">
                    <span className="text-slate-400">AI Confidence</span>
                    <span className="font-bold text-emerald-400">{(selectedZone.confidence * 100).toFixed(1)}%</span>
                  </div>
                </div>

                <div className="space-y-2.5 text-xs">
                  <div className="flex justify-between py-1 border-b border-slate-700/60">
                    <span className="text-slate-400">Estimated Reserves</span>
                    <span className="font-semibold text-slate-200">{selectedZone.estimated_tonnage_mt} MT</span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-700/60">
                    <span className="text-slate-400">Formation Type</span>
                    <span className="font-semibold text-slate-200 capitalize">{selectedZone.geology_type.replace('_', ' ')}</span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-700/60">
                    <span className="text-slate-400">Rock Lithology</span>
                    <span className="font-semibold text-slate-200 capitalize">{selectedZone.rock_type}</span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-700/60">
                    <span className="text-slate-400">Elevation</span>
                    <span className="font-semibold text-slate-200">{selectedZone.elevation_m} m AMSL</span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-400">Surface Area</span>
                    <span className="font-semibold text-slate-200">{selectedZone.area_sq_km} km²</span>
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-slate-500 text-xs py-8 text-center">Click a deposit marker on the map to inspect mineralogy & reserve estimates.</p>
            )}
          </div>

          <div className="pt-4 border-t border-slate-750">
            <div className="flex items-center gap-2 text-xs text-emerald-400">
              <ShieldCheck className="w-4 h-4" />
              <span>Model 1: Sentinel-2 + GSI Synchronized</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
