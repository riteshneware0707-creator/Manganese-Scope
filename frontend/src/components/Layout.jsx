import React from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from './Sidebar';

export default function Layout() {
  const location = useLocation();
  
  const getPageTitle = () => {
    switch (location.pathname) {
      case '/': return 'Reserve Map View';
      case '/production': return 'Production Analytics';
      case '/alerts': return 'Alerts & Risks';
      case '/recommendations': return 'Recommendations';
      default: return 'Dashboard';
    }
  };

  const formattedDate = new Date().toLocaleString('en-US', {
    weekday: 'short', month: 'short', day: 'numeric', 
    hour: '2-digit', minute: '2-digit'
  });

  return (
    <div className="flex min-h-screen bg-slate-900 text-slate-100">
      <Sidebar />
      <div className="flex-1 ml-64">
        <header className="h-20 px-8 flex items-center justify-between border-b border-slate-800 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-10">
          <h2 className="text-2xl font-semibold">{getPageTitle()}</h2>
          <div className="text-slate-400 font-medium">
            {formattedDate}
          </div>
        </header>
        <main className="p-8 h-[calc(100vh-5rem)] overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
