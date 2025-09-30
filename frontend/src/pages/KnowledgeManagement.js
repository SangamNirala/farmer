import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, BookOpen, MessageSquare, CheckSquare } from 'lucide-react';
import KnowledgeBase from '../components/knowledge/KnowledgeBase';
import ReviewQueue from '../components/knowledge/ReviewQueue';
import MyReviews from '../components/knowledge/MyReviews';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function KnowledgeManagement() {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('knowledge'); // 'knowledge', 'review', 'myreviews'

  const tabs = [
    { id: 'knowledge', label: 'Knowledge Base', icon: BookOpen },
    { id: 'review', label: 'Review Queue', icon: MessageSquare },
    { id: 'myreviews', label: 'My Reviews', icon: CheckSquare }
  ];

  const handleBackToDashboard = () => {
    navigate('/admin');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-green-100">
      {/* Header */}
      <div className="bg-gradient-to-r from-green-700 to-green-900 text-white shadow-lg sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={handleBackToDashboard}
                className="flex items-center space-x-2 bg-white/10 hover:bg-white/20 px-4 py-2 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-5 h-5" />
                <span className="hidden sm:inline">Back to Dashboard</span>
              </button>
              <div>
                <h1 className="text-2xl sm:text-3xl font-bold">Knowledge Base Management</h1>
                <p className="text-green-100 text-sm mt-1">Manage agricultural knowledge and expert reviews</p>
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="flex space-x-2 mt-4 border-t border-green-600 pt-4">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                    activeTab === tab.id
                      ? 'bg-white text-green-800 shadow-lg font-semibold'
                      : 'bg-white/10 text-white hover:bg-white/20'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="hidden sm:inline">{tab.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'knowledge' && <KnowledgeBase />}
        {activeTab === 'review' && <ReviewQueue />}
        {activeTab === 'myreviews' && <MyReviews />}
      </div>
    </div>
  );
}

export default KnowledgeManagement;
