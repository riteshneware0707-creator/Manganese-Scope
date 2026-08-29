import React, { useEffect, useState } from 'react';

export default function RiskGauge({ score }) {
  const [animScore, setAnimScore] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => setAnimScore(score || 0), 100);
    return () => clearTimeout(timer);
  }, [score]);

  const rotation = (animScore / 100) * 180;
  
  let riskLabel = "Low";
  let riskColor = "text-emerald-500";
  if (score > 75) { riskLabel = "Critical"; riskColor = "text-red-500"; }
  else if (score > 50) { riskLabel = "High"; riskColor = "text-orange-500"; }
  else if (score > 25) { riskLabel = "Medium"; riskColor = "text-amber-500"; }

  return (
    <div className="flex flex-col items-center justify-center p-6 bg-slate-800 rounded-xl border border-slate-700 shadow-lg h-full">
      <h3 className="text-lg font-semibold text-slate-300 mb-6">Overall Risk Score</h3>
      
      <div className="relative w-64 h-32 overflow-hidden flex items-end justify-center">
        <svg className="absolute top-0 w-64 h-64" viewBox="0 0 200 200" style={{ transform: 'rotate(180deg)' }}>
          <circle cx="100" cy="100" r="80" fill="none" stroke="#10b981" strokeWidth="24" strokeDasharray="125 500" strokeDashoffset="0" />
          <circle cx="100" cy="100" r="80" fill="none" stroke="#f59e0b" strokeWidth="24" strokeDasharray="125 500" strokeDashoffset="-125" />
          <circle cx="100" cy="100" r="80" fill="none" stroke="#f97316" strokeWidth="24" strokeDasharray="125 500" strokeDashoffset="-250" />
          <circle cx="100" cy="100" r="80" fill="none" stroke="#ef4444" strokeWidth="24" strokeDasharray="125 500" strokeDashoffset="-375" />
        </svg>

        <div 
          className="absolute bottom-0 w-1 h-24 bg-slate-100 origin-bottom rounded-t-full transition-transform duration-1000 ease-out z-10"
          style={{ transform: `rotate(${rotation - 90}deg)` }}
        >
          <div className="absolute -bottom-2 -left-1.5 w-4 h-4 rounded-full bg-slate-100" />
        </div>
      </div>

      <div className="mt-8 text-center">
        <div className="text-4xl font-bold text-slate-100">{Math.round(animScore)}</div>
        <div className={`text-xl font-semibold mt-1 ${riskColor}`}>{riskLabel}</div>
      </div>
    </div>
  );
}
