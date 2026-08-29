import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import ActionCard from '../components/ActionCard';
import WhatIfSimulator from '../components/WhatIfSimulator';
import { Sparkles, RefreshCw, Layers, ShieldAlert, Cpu } from 'lucide-react';

export default function Recommendations() {
  const [recommendations, setRecommendations] = useState([]);
  const [filter, setFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const categories = ['All', 'Weather', 'Equipment', 'Exploration', 'Blending'];

  const fetchRecs = async () => {
    try {
      setLoading(true);
      const res = await api.recommendations.getAll();
      setRecommendations(res.data.recommendations || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecs();
  }, []);

  const handleGenerateNew = async () => {
    setGenerating(true);
    try {
      const res = await api.recommendations.getAll(); // Or trigger generator
      setRecommendations(res.data.recommendations || []);
    } catch (e) {
      console.error(e);
    } finally {
      setGenerating(false);
    }
  };

  const filtered = filter === 'All' 
    ? recommendations 
    : recommendations.filter(r => (r.category || '').toLowerCase() === filter.toLowerCase());

  return (
    <div className="flex flex-col gap-6 h-full">
      {/* Header with Filters & AI Optimization Trigger */}
      <div className="flex flex-wrap items-center justify-between gap-4 pb-2 border-b border-slate-800">
        <div className="flex gap-2 overflow-x-auto no-scrollbar">
          {categories.map(c => (
            <button
              key={c}
              onClick={() => setFilter(c)}
              className={`px-4 py-2 rounded-lg font-medium text-xs uppercase tracking-wider transition-all whitespace-nowrap ${
                filter === c 
                  ? 'bg-amber-500 text-slate-900 shadow-md font-bold' 
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700 hover:text-slate-200 border border-slate-700'
              }`}
            >
              {c}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={fetchRecs}
            disabled={loading}
            className="p-2 text-slate-400 hover:text-slate-200 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg transition-colors"
            title="Refresh Recommendations"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-500/10 border border-emerald-500/30 rounded-lg text-xs font-semibold text-emerald-400">
            <Cpu className="w-3.5 h-3.5" />
            Model 4 Decision Engine Ready
          </div>
        </div>
      </div>

      {/* Main Grid: Action Cards (8 cols) + What-If Simulator (4 cols) */}
      <div className="grid grid-cols-12 gap-6 flex-1 min-h-0">
        <div className="col-span-8 overflow-y-auto pr-2 pb-6">
          {loading ? (
            <div className="text-slate-500 text-center py-16 flex flex-col items-center gap-3">
              <RefreshCw className="w-6 h-6 animate-spin text-amber-500" />
              <span>Synthesizing operational recommendations...</span>
            </div>
          ) : (
            <div className="grid grid-cols-2 gap-6">
              {filtered.map((rec, idx) => (
                <ActionCard key={rec.id || idx} action={rec} />
              ))}
              {filtered.length === 0 && (
                <div className="col-span-2 text-slate-400 text-center py-12 bg-slate-800/50 rounded-xl border border-slate-700 border-dashed">
                  No recommendations found for "{filter}". Select another category or run the simulator.
                </div>
              )}
            </div>
          )}
        </div>
        
        <div className="col-span-4 pb-6 min-h-[500px]">
          <WhatIfSimulator />
        </div>
      </div>
    </div>
  );
}
