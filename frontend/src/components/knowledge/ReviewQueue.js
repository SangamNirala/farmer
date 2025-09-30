import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Eye, RefreshCw, Filter, Star } from 'lucide-react';
import ReviewModal from './ReviewModal';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function ReviewQueue() {
  const [queries, setQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedQuery, setSelectedQuery] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [filters, setFilters] = useState({
    ratingThreshold: 3,
    status: 'pending'
  });

  const crops = ['All', 'Coconut', 'Rubber', 'Pepper', 'Banana', 'Rice', 'Vegetables'];

  useEffect(() => {
    fetchReviewQueue();
  }, [filters]);

  const fetchReviewQueue = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({
        rating_threshold: filters.ratingThreshold,
        status: filters.status,
        limit: 50
      });
      
      const response = await axios.get(`${API_URL}/api/knowledge/review-queue?${params.toString()}`);
      setQueries(response.data.queue || []);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching review queue:', error);
      setLoading(false);
    }
  };

  const handleReview = (query) => {
    setSelectedQuery(query);
    setShowModal(true);
  };

  const handleModalClose = (refresh = false) => {
    setShowModal(false);
    setSelectedQuery(null);
    if (refresh) {
      fetchReviewQueue();
    }
  };

  const getRatingStars = (rating) => {
    return Array(5).fill(0).map((_, i) => (
      <Star
        key={i}
        className={`w-4 h-4 ${i < rating ? 'fill-yellow-400 text-yellow-400' : 'text-gray-300'}`}
      />
    ));
  };

  if (showModal && selectedQuery) {
    return <ReviewModal query={selectedQuery} onClose={handleModalClose} />;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-xl shadow-md p-4">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0">
          <div>
            <h2 className="text-xl font-bold text-gray-900">Review Queue</h2>
            <p className="text-gray-600 text-sm mt-1">Low-rated queries that need expert attention</p>
          </div>
          <button
            onClick={fetchReviewQueue}
            className="flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Refresh</span>
          </button>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-4 mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center space-x-2">
            <Filter className="w-5 h-5 text-gray-500" />
            <span className="text-gray-700 font-medium">Filters:</span>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-sm text-gray-700">Rating ≤</label>
            <select
              value={filters.ratingThreshold}
              onChange={(e) => setFilters({ ...filters, ratingThreshold: parseInt(e.target.value) })}
              className="px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            >
              <option value="1">1 Star</option>
              <option value="2">2 Stars</option>
              <option value="3">3 Stars</option>
              <option value="4">4 Stars</option>
            </select>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-sm text-gray-700">Status:</label>
            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
              className="px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            >
              <option value="pending">Pending Review</option>
              <option value="all">All</option>
            </select>
          </div>
        </div>
      </div>

      {/* Queries Table */}
      {loading ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-4 border-b-4 border-green-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading review queue...</p>
        </div>
      ) : queries.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <p className="text-gray-600 text-lg">No queries need review at this time.</p>
          <p className="text-gray-500 text-sm mt-2">All low-rated queries have been reviewed!</p>
        </div>
      ) : (
        <div className="bg-white rounded-xl shadow-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Query
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Rating
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Language
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Context
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {queries.map((query) => (
                  <tr key={query.query_id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">
                      <div className="max-w-xs">
                        <p className="text-sm text-gray-900 line-clamp-2 font-malayalam">
                          {query.query}
                        </p>
                        {query.feedback_comment && (
                          <p className="text-xs text-gray-500 mt-1">
                            Feedback: {query.feedback_comment}
                          </p>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center space-x-1">
                        {getRatingStars(query.rating)}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-semibold rounded ${
                        query.language === 'malayalam' 
                          ? 'bg-purple-100 text-purple-700' 
                          : 'bg-blue-100 text-blue-700'
                      }`}>
                        {query.language}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-sm text-gray-900">
                        {query.context?.location && (
                          <div>📍 {query.context.location}</div>
                        )}
                        {query.context?.crop && (
                          <div>🌿 {query.context.crop}</div>
                        )}
                        {query.context?.season && (
                          <div>☀️ {query.context.season}</div>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(query.timestamp).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {query.has_expert_review ? (
                        <span className={`px-2 py-1 text-xs font-semibold rounded ${
                          query.review_status === 'approved' ? 'bg-green-100 text-green-700' :
                          query.review_status === 'rejected' ? 'bg-red-100 text-red-700' :
                          'bg-yellow-100 text-yellow-700'
                        }`}>
                          {query.review_status || 'pending'}
                        </span>
                      ) : (
                        <span className="px-2 py-1 text-xs font-semibold rounded bg-gray-100 text-gray-700">
                          No review
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm">
                      <button
                        onClick={() => handleReview(query)}
                        className="inline-flex items-center space-x-1 text-green-600 hover:text-green-700 font-semibold"
                      >
                        <Eye className="w-4 h-4" />
                        <span>Review</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination Info */}
          <div className="bg-gray-50 px-6 py-3 border-t border-gray-200">
            <p className="text-sm text-gray-700">
              Showing <span className="font-semibold">{queries.length}</span> queries
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

export default ReviewQueue;