import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';

export default function StatsCard({ icon: Icon, label, value, trend, trendValue, color = "amber" }) {
  const isUp = trend === 'up';
  
  const colorMap = {
    amber: { bg: 'bg-amber-500/10', text: 'text-amber-500' },
    emerald: { bg: 'bg-emerald-500/10', text: 'text-emerald-500' },
    red: { bg: 'bg-red-500/10', text: 'text-red-500' },
    blue: { bg: 'bg-blue-500/10', text: 'text-blue-500' },
  };
  
  const c = colorMap[color] || colorMap.amber;

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-slate-400 font-medium mb-1">{label}</p>
          <h3 className="text-3xl font-bold text-slate-100">{value}</h3>
        </div>
        {Icon && (
          <div className={`p-3 rounded-lg ${c.bg}`}>
            <Icon className={`w-6 h-6 ${c.text}`} />
          </div>
        )}
      </div>
      {trendValue && (
        <div className="mt-4 flex items-center gap-1">
          {isUp ? (
            <ArrowUpRight className="w-4 h-4 text-emerald-500" />
          ) : (
            <ArrowDownRight className="w-4 h-4 text-red-500" />
          )}
          <span className={`text-sm font-medium ${isUp ? 'text-emerald-500' : 'text-red-500'}`}>
            {trendValue}
          </span>
          <span className="text-sm text-slate-500 ml-1">vs last period</span>
        </div>
      )}
    </div>
  );
}
