import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { RefreshCw, Calendar, ArrowLeft } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import MetricsCards from '../components/admin/MetricsCards';
import RatingChart from '../components/admin/RatingChart';
import TrendChart from '../components/admin/TrendChart';
import DistrictTable from '../components/admin/DistrictTable';
import CommonQueries from '../components/admin/CommonQueries';
import LowRatedQueries from '../components/admin/LowRatedQueries';
import CropWiseAnalytics from '../components/admin/CropWiseAnalytics';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function AdminDashboard() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [dateRange, setDateRange] = useState(7); // Default: 7 days
  const [error, setError] = useState(null);

  // Analytics data states
  const [overview, setOverview] = useState(null);
  const [feedbackSummary, setFeedbackSummary] = useState(null);
  const [districtData, setDistrictData] = useState(null);
  const [cropData, setCropData] = useState(null);
  const [commonQueries, setCommonQueries] = useState(null);
  const [lowRatedQueries, setLowRatedQueries] = useState(null);

  useEffect(() => {
    fetchAllAnalytics();
  }, [dateRange]);

  const fetchAllAnalytics = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch all analytics endpoints in parallel
      const [overviewRes, feedbackRes, districtRes, cropRes, commonQueriesRes, lowRatedRes] = await Promise.all([
        axios.get(`${API_URL}/api/analytics/overview?days=${dateRange}`),
        axios.get(`${API_URL}/api/analytics/feedback-summary?days=${dateRange}`),
        axios.get(`${API_URL}/api/analytics/district-wise?days=${dateRange}`),
        axios.get(`${API_URL}/api/analytics/crop-wise?days=${dateRange}`),
        axios.get(`${API_URL}/api/analytics/common-queries?days=${dateRange}&limit=10`),
        axios.get(`${API_URL}/api/analytics/low-rated-queries?threshold=3&days=${dateRange}&limit=10`)
      ]);

      setOverview(overviewRes.data);
      setFeedbackSummary(feedbackRes.data);
      setDistrictData(districtRes.data);
      setCropData(cropRes.data);
      setCommonQueries(commonQueriesRes.data);
      setLowRatedQueries(lowRatedRes.data);

      setLoading(false);
    } catch (err) {
      console.error('Error fetching analytics:', err);
      setError('Failed to load analytics data. Please try again.');
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchAllAnalytics();
    setRefreshing(false);
  };

  const handleBackToApp = () => {
    navigate('/');
  };

  if (loading && !overview) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-green-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-green-600 mx-auto mb-4"></div>
          <p className="text-green-800 text-lg font-semibold">Loading Analytics Dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-green-100 flex items-center justify-center">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md">
          <div className="text-red-600 text-center mb-4">
            <svg className="w-16 h-16 mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <p className="text-lg font-semibold">{error}</p>
          </div>
          <button
            onClick={handleRefresh}
            className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 rounded-lg transition-colors"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-green-100">
      {/* Header */}
      <header className="bg-gradient-to-r from-green-700 to-green-900 text-white shadow-lg sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="flex items-center gap-4">
              <button
                onClick={handleBackToApp}
                className="flex items-center gap-2 bg-white/20 hover:bg-white/30 px-4 py-2 rounded-lg transition-colors backdrop-blur-sm"
              >
                <ArrowLeft className="w-5 h-5" />
                <span className="font-semibold">Back to App</span>
              </button>
              <button
                onClick={() => navigate('/admin/knowledge')}
                className="flex items-center gap-2 bg-white/20 hover:bg-white/30 px-4 py-2 rounded-lg transition-colors backdrop-blur-sm"
              >
                <span className="font-semibold">📚 Knowledge Base</span>
              </button>
              <div>
                <h1 className="text-2xl sm:text-3xl font-bold">📊 Analytics Dashboard</h1>
                <p className="text-green-100 text-sm mt-1">Digital Krishi Officer - Admin Panel</p>
              </div>
            </div>

            {/* Controls */}
            <div className="flex items-center gap-3">
              {/* Date Range Filter */}
              <div className="flex items-center gap-2 bg-white/20 rounded-lg p-1 backdrop-blur-sm">
                <button
                  onClick={() => setDateRange(7)}
                  className={`px-4 py-2 rounded-md text-sm font-semibold transition-colors ${
                    dateRange === 7
                      ? 'bg-white text-green-700'
                      : 'text-white hover:bg-white/20'
                  }`}
                >
                  7 Days
                </button>
                <button
                  onClick={() => setDateRange(30)}
                  className={`px-4 py-2 rounded-md text-sm font-semibold transition-colors ${
                    dateRange === 30
                      ? 'bg-white text-green-700'
                      : 'text-white hover:bg-white/20'
                  }`}
                >
                  30 Days
                </button>
                <button
                  onClick={() => setDateRange(90)}
                  className={`px-4 py-2 rounded-md text-sm font-semibold transition-colors ${
                    dateRange === 90
                      ? 'bg-white text-green-700'
                      : 'text-white hover:bg-white/20'
                  }`}
                >
                  90 Days
                </button>
              </div>

              {/* Refresh Button */}
              <button
                onClick={handleRefresh}
                disabled={refreshing}
                className="flex items-center gap-2 bg-white/20 hover:bg-white/30 px-4 py-2 rounded-lg transition-colors backdrop-blur-sm disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <RefreshCw className={`w-5 h-5 ${refreshing ? 'animate-spin' : ''}`} />
                <span className="font-semibold hidden sm:inline">Refresh</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Metrics Cards */}
        <MetricsCards overview={overview} />

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <RatingChart feedbackSummary={feedbackSummary} />
          <TrendChart overview={overview} />
        </div>

        {/* District and Crop Analytics */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <DistrictTable districtData={districtData} />
          <CropWiseAnalytics cropData={cropData} />
        </div>

        {/* Common Queries */}
        <CommonQueries commonQueries={commonQueries} />

        {/* Low-Rated Queries */}
        <LowRatedQueries lowRatedQueries={lowRatedQueries} />
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-green-200 py-6 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-600">
          <p className="text-sm">
            🌾 Digital Krishi Officer Analytics Dashboard | Last updated: {new Date().toLocaleString()}
          </p>
        </div>
      </footer>
    </div>
  );
}

export default AdminDashboard;
