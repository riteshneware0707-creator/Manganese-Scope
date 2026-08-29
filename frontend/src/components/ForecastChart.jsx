import React from 'react';
import { ComposedChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Line, Legend } from 'recharts';

export default function ForecastChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-slate-500 bg-slate-800 rounded-xl border border-slate-700 p-8">
        Loading 7-day production forecaster...
      </div>
    );
  }

  const formattedData = data.map(item => {
    let dateStr = item.date;
    if (typeof item.date === 'string' && item.date.length > 5) {
      dateStr = item.date.substring(5); // e.g. 08-28
    }
    return {
      date: dateStr,
      predicted_tonnage: item.predicted_tonnage ?? item.predicted ?? 0,
      lower_bound: item.lower_bound ?? item.lower ?? 0,
      upper_bound: item.upper_bound ?? item.upper ?? 0,
      target: item.target ?? 2600
    };
  });

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg h-full flex flex-col">
      <div className="flex justify-between items-center mb-4">
        <div>
          <h3 className="text-lg font-semibold text-slate-100">7-Day AI Production Forecast</h3>
          <p className="text-xs text-slate-400">Prophet / Seasonality ML Ensemble with 85% Confidence Intervals</p>
        </div>
        <span className="px-2.5 py-1 text-xs font-semibold rounded bg-amber-500/10 text-amber-400 border border-amber-500/30">
          Model 2 Active
        </span>
      </div>

      <div className="flex-1 min-h-[280px]">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={formattedData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
            <defs>
              <linearGradient id="colorConfidence" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.25}/>
                <stop offset="95%" stopColor="#f59e0b" stopOpacity={0.05}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
            <XAxis dataKey="date" stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} tickLine={false} />
            <YAxis stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} tickLine={false} axisLine={false} domain={['dataMin - 300', 'dataMax + 300']} />
            <Tooltip 
              contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f1f5f9', borderRadius: '8px' }}
              itemStyle={{ color: '#cbd5e1' }}
            />
            <Legend wrapperStyle={{ paddingTop: '12px', fontSize: '12px' }} />
            
            <Area 
              type="monotone" 
              dataKey="upper_bound" 
              stroke="none" 
              fill="url(#colorConfidence)" 
              name="Confidence Interval (Upper)"
            />
            
            <Line 
              type="stepAfter" 
              dataKey="target" 
              stroke="#ef4444" 
              strokeDasharray="5 5" 
              name="Target Output (2,600 t)" 
              strokeWidth={2} 
              dot={false} 
            />
            
            <Line 
              type="monotone" 
              dataKey="predicted_tonnage" 
              stroke="#f59e0b" 
              name="AI Forecast (Tons)" 
              strokeWidth={3} 
              dot={{ r: 4, fill: '#f59e0b', strokeWidth: 1 }} 
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
