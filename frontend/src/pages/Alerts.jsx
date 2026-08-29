import React, { useState, useEffect } from 'react';
import { api, connectAlertWebSocket } from '../api/client';
import RiskGauge from '../components/RiskGauge';
import AlertFeed from '../components/AlertFeed';
import StatsCard from '../components/StatsCard';
import { TrendingDown, CalendarX2, DollarSign, AlertTriangle, ShieldAlert } from 'lucide-react';

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [alertsRes, riskRes] = await Promise.all([
          api.alerts.getAll(),
          api.alerts.getRiskScore()
        ]);
        setAlerts(alertsRes.data.alerts || []);
        setRiskData(riskRes.data || null);
      } catch (e) {
        console.error("Failed to load alerts", e);
      } finally {
        setLoading(false);
      }
    };
    fetchAll();

    const ws = connectAlertWebSocket((newAlert) => {
      if (newAlert && newAlert.title) {
        setAlerts(prev => [newAlert, ...prev]);
      }
    });

    return () => {
      try { ws.close(); } catch (e) {}
    };
  }, []);

  const totalTonsShort = alerts.reduce((sum, a) => sum + (a.impact_tons || 0), 0);
  const totalDaysAffected = alerts.reduce((sum, a) => sum + (a.impact_days || 0), 0);
  const estRevenueImpact = alerts.reduce((sum, a) => sum + (a.impact_revenue || (a.impact_tons || 0) * 120), 0);

  const breakdownObj = riskData?.breakdown || {
    weather: 40,
    equipment: 30,
    blasting: 20,
    supply_chain: 10
  };

  const overallScore = riskData?.overall_risk ?? (riskData?.probability ? riskData.probability * 100 : 45.0);

  return (
    <div className="flex flex-col gap-6 h-full">
      {/* Top Section: Risk Gauge & Risk Breakdown + Alert Feed */}
      <div className="grid grid-cols-12 gap-6 min-h-[460px]">
        <div className="col-span-5 h-full flex flex-col gap-6">
          <div className="flex-1">
            <RiskGauge score={overallScore} />
          </div>
          
          <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 shadow-lg">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-base font-semibold text-slate-100 flex items-center gap-2">
                <ShieldAlert className="w-4 h-4 text-amber-500" />
                Root Cause Contribution
              </h3>
              <span className="text-xs text-slate-400">Random Forest Diagnostics</span>
            </div>
            
            <div className="space-y-3.5">
              {Object.entries(breakdownObj).map(([key, val]) => (
                <div key={key}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="capitalize text-slate-300 font-medium">{key.replace('_', ' ')}</span>
                    <span className="font-bold text-slate-100">{val}% Factor</span>
                  </div>
                  <div className="w-full h-2 bg-slate-700 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all duration-500 ${
                        val > 35 ? 'bg-red-500' : val > 25 ? 'bg-orange-500' : val > 15 ? 'bg-amber-500' : 'bg-emerald-500'
                      }`}
                      style={{ width: `${Math.min(100, Math.max(5, val))}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
        
        <div className="col-span-7 h-full">
          <AlertFeed alerts={alerts} />
        </div>
      </div>

      {/* Bottom KPI Cards: Cumulative Impact */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-4">
          <StatsCard 
            icon={TrendingDown} 
            label="Cumulative Tons at Risk" 
            value={`${Math.round(totalTonsShort).toLocaleString()} t`} 
            trend="down" 
            trendValue="Pit 3 + Face B Shortfalls" 
            color="red" 
          />
        </div>
        <div className="col-span-4">
          <StatsCard 
            icon={CalendarX2} 
            label="Downtime / Delay Impact" 
            value={`${totalDaysAffected} Days`} 
            trend="down" 
            trendValue="Estimated Production Delay" 
            color="amber" 
          />
        </div>
        <div className="col-span-4">
          <StatsCard 
            icon={DollarSign} 
            label="Estimated Financial Exposure" 
            value={`$${Math.round(estRevenueImpact).toLocaleString()}`} 
            trend="down" 
            trendValue="At $120/ton standard Mn" 
            color="red" 
          />
        </div>
      </div>
    </div>
  );
}
