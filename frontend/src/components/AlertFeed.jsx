import React from 'react';
import { AlertCircle, Clock } from 'lucide-react';

export default function AlertFeed({ alerts }) {
  const getSeverityStyle = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'bg-red-500/10 text-red-500 border-red-500/20';
      case 'high': return 'bg-orange-500/10 text-orange-500 border-orange-500/20';
      case 'medium': return 'bg-amber-500/10 text-amber-500 border-amber-500/20';
      default: return 'bg-blue-500/10 text-blue-500 border-blue-500/20';
    }
  };

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 shadow-lg flex flex-col h-full overflow-hidden">
      <div className="p-6 border-b border-slate-700 flex justify-between items-center">
        <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
          <AlertCircle className="w-5 h-5 text-amber-500" />
          Live Alert Feed
        </h3>
        <span className="text-sm font-medium text-slate-400">{alerts?.length || 0} alerts</span>
      </div>
      <div className="flex-1 overflow-y-auto p-4">
        {alerts && alerts.length > 0 ? (
          <div className="space-y-3">
            {alerts.map((alert) => (
              <div 
                key={alert.id} 
                className={`p-4 rounded-lg border bg-slate-800/50 hover:bg-slate-700/50 transition-colors cursor-pointer ${
                  alert.resolved ? 'opacity-50' : ''
                } ${getSeverityStyle(alert.severity)}`}
              >
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-current"></div>
                    <span className="text-xs font-bold uppercase tracking-wider">{alert.severity}</span>
                  </div>
                  <div className="flex items-center gap-1 text-xs opacity-80">
                    <Clock className="w-3 h-3" />
                    {new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
                <h4 className={`font-medium text-slate-100 mb-1 ${alert.resolved ? 'line-through' : ''}`}>
                  {alert.title}
                </h4>
                <p className="text-sm text-slate-400 line-clamp-2">{alert.description}</p>
              </div>
            ))}
          </div>
        ) : (
          <div className="h-full flex items-center justify-center text-slate-500">
            No active alerts
          </div>
        )}
      </div>
    </div>
  );
}
