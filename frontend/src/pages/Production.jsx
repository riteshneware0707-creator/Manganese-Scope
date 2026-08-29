import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import StatsCard from '../components/StatsCard';
import ProductionGauge from '../components/ProductionGauge';
import ForecastChart from '../components/ForecastChart';
import EquipmentChart from '../components/EquipmentChart';
import { Activity, BarChart2, Zap, CloudLightning, RefreshCw } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

export default function Production() {
  const [today, setToday] = useState(null);
  const [forecast, setForecast] = useState([]);
  const [equipment, setEquipment] = useState([]);
  const [loading, setLoading] = useState(true);

  const monthlyData = [
    { month: 'Jan', val: 78500 }, { month: 'Feb', val: 81200 }, { month: 'Mar', val: 84000 },
    { month: 'Apr', val: 86500 }, { month: 'May', val: 85000 }, { month: 'Jun', val: 51200, monsoon: true },
    { month: 'Jul', val: 42300, monsoon: true }, { month: 'Aug', val: 44800, monsoon: true }, { month: 'Sep', val: 58000, monsoon: true },
    { month: 'Oct', val: 79000 }, { month: 'Nov', val: 83500 }, { month: 'Dec', val: 87000 }
  ];

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [todayRes, forecastRes, eqRes] = await Promise.all([
          api.production.getToday(),
          api.production.getForecast(),
          api.production.getEquipment()
        ]);
        setToday(todayRes.data);
        setForecast(forecastRes.data.forecasts || forecastRes.data.forecast || []);
        setEquipment(eqRes.data.equipment || eqRes.data || []);
      } catch (e) {
        console.error("Failed to fetch production data", e);
      } finally {
        setLoading(false);
      }
    };
    fetchAll();
  }, []);

  const progressPct = today?.progress_pct ?? today?.pct_complete ?? 0;
  const actualTons = today?.actual_tonnage ? Math.round(today.actual_tonnage).toLocaleString() : '2,140';
  const targetTons = today?.target_tonnage ? Math.round(today.target_tonnage).toLocaleString() : '2,600';

  return (
    <div className="flex flex-col gap-6">
      {/* Top Stat KPI Cards */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-3">
          <StatsCard 
            icon={Activity} 
            label="Daily Ore Output" 
            value={`${actualTons} t`} 
            trend={progressPct >= 90 ? "up" : "down"} 
            trendValue={`${progressPct}% of target`} 
            color="amber" 
          />
        </div>
        <div className="col-span-3">
          <StatsCard 
            icon={BarChart2} 
            label="Average Ore Grade" 
            value="34.8% Mn" 
            trend="up" 
            trendValue="+1.2% Premium" 
            color="emerald" 
          />
        </div>
        <div className="col-span-3">
          <StatsCard 
            icon={Zap} 
            label="Fleet Active Uptime" 
            value="104.5 h" 
            trend="up" 
            trendValue="10/12 Assets Active" 
            color="blue" 
          />
        </div>
        <div className="col-span-3">
          <StatsCard 
            icon={CloudLightning} 
            label="Weather Impact Risk" 
            value="Monsoon Alert" 
            trend="down" 
            trendValue="24mm Rain Forecast" 
            color="red" 
          />
        </div>
      </div>

      {/* Middle Row: Gauge & 7-Day Forecast Chart */}
      <div className="grid grid-cols-12 gap-6 min-h-[380px]">
        <div className="col-span-4 h-full">
          <ProductionGauge 
            percentage={progressPct} 
            value={`${actualTons} / ${targetTons} t`}
            label="Today's Target Progress"
          />
        </div>
        <div className="col-span-8 h-full">
          <ForecastChart data={forecast} />
        </div>
      </div>

      {/* Bottom Row: Monthly Monsoon Seasonality & Equipment Status Donut */}
      <div className="grid grid-cols-12 gap-6 min-h-[380px]">
        <div className="col-span-6 h-full bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg flex flex-col">
          <div className="flex justify-between items-center mb-4">
            <div>
              <h3 className="text-lg font-semibold text-slate-100">Annual Production Seasonality (Tons)</h3>
              <p className="text-xs text-slate-400">Historical monsoon production dip pattern (June - September)</p>
            </div>
            <div className="flex gap-3 text-xs">
              <div className="flex items-center gap-1.5"><div className="w-3 h-3 bg-amber-500 rounded-sm"></div><span className="text-slate-300">Dry Season</span></div>
              <div className="flex items-center gap-1.5"><div className="w-3 h-3 bg-blue-500 rounded-sm"></div><span className="text-slate-300">Monsoon Period</span></div>
            </div>
          </div>

          <div className="flex-1 min-h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis dataKey="month" stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} tickLine={false} />
                <YAxis stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} tickLine={false} axisLine={false} tickFormatter={(v) => `${v/1000}k`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f1f5f9', borderRadius: '8px' }}
                  formatter={(val) => [`${val.toLocaleString()} tons`, 'Monthly Output']}
                  cursor={{ fill: '#334155', opacity: 0.3 }}
                />
                <Bar dataKey="val" radius={[4, 4, 0, 0]}>
                  {monthlyData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.monsoon ? '#3b82f6' : '#f59e0b'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        <div className="col-span-6 h-full">
          <EquipmentChart data={equipment} />
        </div>
      </div>
    </div>
  );
}
