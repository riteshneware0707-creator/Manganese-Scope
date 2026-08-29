import React from 'react';
import { NavLink } from 'react-router-dom';
import { Map, Activity, Bell, Lightbulb, Pickaxe } from 'lucide-react';

export default function Sidebar() {
  const navItems = [
    { to: '/', icon: Map, label: 'Map View' },
    { to: '/production', icon: Activity, label: 'Production' },
    { to: '/alerts', icon: Bell, label: 'Alerts' },
    { to: '/recommendations', icon: Lightbulb, label: 'Recommendations' }
  ];

  return (
    <aside className="w-64 h-screen bg-slate-800 border-r border-slate-700 flex flex-col fixed left-0 top-0">
      <div className="p-6 flex items-center gap-3 border-b border-slate-700">
        <Pickaxe className="w-8 h-8 text-amber-500" />
        <h1 className="text-xl font-bold text-slate-100">ManganeseScope</h1>
      </div>
      
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) => 
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive 
                  ? 'bg-amber-500/10 text-amber-500' 
                  : 'text-slate-400 hover:bg-slate-700/50 hover:text-slate-200'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-700 flex items-center justify-center gap-2 text-sm text-slate-400">
        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></div>
        Systems Online
      </div>
    </aside>
  );
}
