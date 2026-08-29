import React, { useEffect, useState } from 'react';

export default function ProductionGauge({ percentage, value, label }) {
  const [animPercentage, setAnimPercentage] = useState(0);
  
  useEffect(() => {
    const timer = setTimeout(() => setAnimPercentage(percentage || 0), 100);
    return () => clearTimeout(timer);
  }, [percentage]);

  const radius = 90;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (animPercentage / 100) * circumference;
  
  let strokeColor = "#10b981"; // emerald
  if (animPercentage < 50) strokeColor = "#ef4444"; // red
  else if (animPercentage < 80) strokeColor = "#f59e0b"; // amber

  return (
    <div className="flex flex-col items-center justify-center p-6 bg-slate-800 rounded-xl border border-slate-700 shadow-lg h-full min-h-[300px]">
      <div className="relative w-64 h-64 flex items-center justify-center">
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 200 200">
          <circle
            className="text-slate-700"
            strokeWidth="16"
            stroke="currentColor"
            fill="transparent"
            r={radius}
            cx="100"
            cy="100"
          />
          <circle
            className="transition-all duration-1000 ease-out"
            strokeWidth="16"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            stroke={strokeColor}
            fill="transparent"
            r={radius}
            cx="100"
            cy="100"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-5xl font-bold text-slate-100">{Math.round(animPercentage)}%</span>
          <span className="text-lg text-slate-400 mt-1">{value}</span>
        </div>
      </div>
      <h3 className="text-lg font-semibold text-slate-300 mt-4">{label}</h3>
    </div>
  );
}
