import React from 'react';
import { Routes, Route } from 'react-router-dom';
import './App.css';
import MainApp from './pages/MainApp';
import AdminDashboard from './pages/AdminDashboard';

function App() {
  return (
    <Routes>
      <Route path="/" element={<MainApp />} />
      <Route path="/admin" element={<AdminDashboard />} />
    </Routes>
  );
}

export default App;
