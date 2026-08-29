import React from 'react';
import { Tag, ArrowUpRight } from 'lucide-react';

export default function ActionCard({ action }) {
  const { title, description, category, priority, impact_estimate, status } = action;
  
  const pVal = typeof priority === 'number' ? priority : parseInt(String(priority).replace('P', '')) || 3;

  const getPriorityBadge = (p) => {
    if (p >= 5 || p === 1) return { label: 'P1 CRITICAL', style: 'bg-red-500/20 text-red-400 border-red-500/30' };
    if (p === 4 || p === 2) return { label: 'P2 HIGH', style: 'bg-orange-500/20 text-orange-400 border-orange-500/30' };
    if (p === 3) return { label: 'P3 MEDIUM', style: 'bg-amber-500/20 text-amber-400 border-amber-500/30' };
    return { label: 'P4 ROUTINE', style: 'bg-blue-500/20 text-blue-400 border-blue-500/30' };
  };

  const getStatusColor = (s) => {
    switch (s?.toLowerCase()) {
      case 'completed': return 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30';
      case 'in_progress': return 'text-amber-400 bg-amber-500/10 border-amber-500/30';
      default: return 'text-slate-400 bg-slate-700/40 border-slate-600/30';
    }
  };

  const badge = getPriorityBadge(pVal);

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg hover:border-slate-600 transition-all flex flex-col justify-between h-full group">
      <div>
        <div className="flex justify-between items-start mb-3">
          <span className={`px-2.5 py-1 text-xs font-bold rounded-md border ${badge.style}`}>
            {badge.label}
          </span>
          <span className={`px-2.5 py-0.5 text-xs font-semibold rounded-full border ${getStatusColor(status)}`}>
            {status?.replace('_', ' ').toUpperCase() || 'PENDING'}
          </span>
        </div>
        
        <h3 className="text-base font-bold text-slate-100 mb-2 group-hover:text-amber-400 transition-colors">
          {title}
        </h3>
        <p className="text-xs text-slate-400 leading-relaxed mb-4">{description}</p>
      </div>
      
      <div className="pt-4 border-t border-slate-700/80 space-y-2">
        <div className="text-xs font-medium text-emerald-400 flex items-center gap-1">
          <ArrowUpRight className="w-3.5 h-3.5" />
          <span>{impact_estimate}</span>
        </div>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-1.5 text-[11px] text-slate-400 bg-slate-900/60 px-2 py-0.5 rounded border border-slate-750">
            <Tag className="w-3 h-3 text-amber-500" />
            <span className="capitalize">{category}</span>
          </div>
          <span className="text-[11px] text-slate-500">Auto-generated via Model 4</span>
        </div>
      </div>
    </div>
  );
}
