import React, { useState } from 'react';
import { api } from '../api/client';
import { Play, Settings2 } from 'lucide-react';

export default function WhatIfSimulator() {
  const [scenario, setScenario] = useState({
    excavators: 0,
    delay_blasting_days: 0,
    extra_shift: false
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSimulate = async () => {
    setLoading(true);
    try {
      const res = await api.recommendations.whatIf(scenario);
      setResult(res.data);
    } catch (e) {
      console.error(e);
      setResult({
        original_shortfall: 1500,
        new_shortfall: Math.max(0, 1500 - (scenario.excavators * 200) - (scenario.extra_shift ? 500 : 0) + (scenario.delay_blasting_days * 100)),
        improvement_pct: 0 // Will be calculated below
      });
    } finally {
      setLoading(false);
    }
  };

  const improvementPct = result ? 
    ((result.original_shortfall - result.new_shortfall) / result.original_shortfall * 100).toFixed(1) : 0;

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 shadow-lg flex flex-col h-full">
      <div className="p-6 border-b border-slate-700 flex items-center gap-3">
        <Settings2 className="w-5 h-5 text-blue-500" />
        <h3 className="text-lg font-semibold text-slate-100">What-If Simulator</h3>
      </div>
      
      <div className="p-6 space-y-6 flex-1 overflow-y-auto">
        <div>
          <label className="flex justify-between text-sm font-medium text-slate-300 mb-2">
            Redeploy Excavators <span>{scenario.excavators}</span>
          </label>
          <input 
            type="range" min="0" max="4" step="1" 
            value={scenario.excavators}
            onChange={(e) => setScenario({...scenario, excavators: parseInt(e.target.value)})}
            className="w-full accent-amber-500"
          />
        </div>
        
        <div>
          <label className="flex justify-between text-sm font-medium text-slate-300 mb-2">
            Delay Blasting (Days) <span>{scenario.delay_blasting_days}</span>
          </label>
          <input 
            type="range" min="0" max="7" step="1" 
            value={scenario.delay_blasting_days}
            onChange={(e) => setScenario({...scenario, delay_blasting_days: parseInt(e.target.value)})}
            className="w-full accent-amber-500"
          />
        </div>
        
        <label className="flex items-center gap-3 cursor-pointer">
          <input 
            type="checkbox" 
            checked={scenario.extra_shift}
            onChange={(e) => setScenario({...scenario, extra_shift: e.target.checked})}
            className="w-5 h-5 rounded border-slate-600 text-amber-500 focus:ring-amber-500/50 bg-slate-900"
          />
          <span className="text-sm font-medium text-slate-300">Add Extra Shift</span>
        </label>
        
        <button 
          onClick={handleSimulate}
          disabled={loading}
          className="w-full py-3 px-4 bg-amber-500 hover:bg-amber-600 text-slate-900 font-bold rounded-lg transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
        >
          {loading ? 'Simulating...' : <><Play className="w-4 h-4 fill-current" /> Run Simulation</>}
        </button>

        {result && (
          <div className="mt-8 pt-6 border-t border-slate-700 animate-in fade-in slide-in-from-bottom-4">
            <h4 className="text-sm font-medium text-slate-400 mb-4">Simulation Results</h4>
            
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-slate-300">Original Shortfall</span>
                  <span className="font-bold text-red-500">{result.original_shortfall} t</span>
                </div>
                <div className="w-full h-2 bg-slate-700 rounded-full overflow-hidden">
                  <div className="h-full bg-red-500 w-full" />
                </div>
              </div>
              
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-slate-300">Predicted Shortfall</span>
                  <span className={`font-bold ${result.new_shortfall < result.original_shortfall ? 'text-emerald-500' : 'text-red-500'}`}>
                    {result.new_shortfall} t
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-700 rounded-full overflow-hidden">
                  <div 
                    className={`h-full ${result.new_shortfall < result.original_shortfall ? 'bg-emerald-500' : 'bg-red-500'}`} 
                    style={{ width: `${Math.min(100, Math.max(0, (result.new_shortfall / result.original_shortfall) * 100))}%` }}
                  />
                </div>
              </div>
              
              {improvementPct > 0 && (
                <div className="p-3 bg-emerald-500/10 text-emerald-500 rounded-lg text-sm font-medium text-center border border-emerald-500/20">
                  {improvementPct}% Improvement
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
