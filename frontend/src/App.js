import React from 'react';
import { Routes, Route } from 'react-router-dom';
import './App.css';
import MainApp from './pages/MainApp';
import AdminDashboard from './pages/AdminDashboard';
import KnowledgeManagement from './pages/KnowledgeManagement';

function App() {
  return (
    <Routes>
      <Route path="/" element={<MainApp />} />
      <Route path="/admin" element={<AdminDashboard />} />
      <Route path="/admin/knowledge" element={<KnowledgeManagement />} />
    </Routes>
  );
}

export default App;
