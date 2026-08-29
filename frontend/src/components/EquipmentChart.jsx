import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

export default function EquipmentChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="h-full flex items-center justify-center text-slate-500 bg-slate-800 rounded-xl border border-slate-700">No equipment data</div>;
  }

  const statusCounts = data.reduce((acc, curr) => {
    acc[curr.status] = (acc[curr.status] || 0) + 1;
    return acc;
  }, {});

  const chartData = [
    { name: 'Active', value: statusCounts['active'] || 0, color: '#10b981' },
    { name: 'Maintenance', value: statusCounts['maintenance'] || 0, color: '#f59e0b' },
    { name: 'Idle', value: statusCounts['idle'] || 0, color: '#64748b' }
  ].filter(d => d.value > 0);

  const total = chartData.reduce((sum, d) => sum + d.value, 0);

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg h-full flex flex-col">
      <h3 className="text-lg font-semibold text-slate-100 mb-2">Equipment Status</h3>
      <div className="flex-1 min-h-[300px] relative">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              innerRadius={80}
              outerRadius={110}
              paddingAngle={5}
              dataKey="value"
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} stroke="rgba(0,0,0,0)" />
              ))}
            </Pie>
            <Tooltip 
              contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f1f5f9', borderRadius: '0.5rem' }}
              itemStyle={{ color: '#cbd5e1' }}
            />
            <Legend verticalAlign="bottom" height={36} />
          </PieChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none pb-8">
          <span className="text-4xl font-bold text-slate-100">{total}</span>
          <span className="text-sm text-slate-400">Total Machines</span>
        </div>
      </div>
    </div>
  );
}
