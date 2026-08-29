import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import MapView from './pages/MapView';
import Production from './pages/Production';
import Alerts from './pages/Alerts';
import Recommendations from './pages/Recommendations';

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<MapView />} />
        <Route path="production" element={<Production />} />
        <Route path="alerts" element={<Alerts />} />
        <Route path="recommendations" element={<Recommendations />} />
      </Route>
    </Routes>
  );
}
