import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { RefreshCw, Star, CheckCircle, XCircle, Clock } from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function MyReviews() {
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedReview, setSelectedReview] = useState(null);

  useEffect(() => {
    fetchMyReviews();
  }, [statusFilter]);

  const fetchMyReviews = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({ expert_id: 'expert' });
      if (statusFilter) {
        params.append('status', statusFilter);
      }
      
      const response = await axios.get(`${API_URL}/api/knowledge/my-reviews?${params.toString()}`);
      setReviews(response.data.reviews || []);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching my reviews:', error);
      setLoading(false);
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

  const getStatusBadge = (status) => {
    const badges = {
      pending: { icon: Clock, color: 'bg-yellow-100 text-yellow-700', label: 'Pending' },
      approved: { icon: CheckCircle, color: 'bg-green-100 text-green-700', label: 'Approved' },
      rejected: { icon: XCircle, color: 'bg-red-100 text-red-700', label: 'Rejected' }
    };

    const badge = badges[status] || badges.pending;
    const Icon = badge.icon;

    return (
      <span className={`inline-flex items-center space-x-1 px-3 py-1 rounded-full text-sm font-semibold ${badge.color}`}>
        <Icon className="w-4 h-4" />
        <span>{badge.label}</span>
      </span>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-xl shadow-md p-4">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0">
          <div>
            <h2 className="text-xl font-bold text-gray-900">My Reviews</h2>
            <p className="text-gray-600 text-sm mt-1">Track your submitted expert reviews</p>
          </div>
          <button
            onClick={fetchMyReviews}
            className="flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Refresh</span>
          </button>
        </div>

        {/* Filters */}
        <div className="flex items-center space-x-4 mt-4 pt-4 border-t border-gray-200">
          <span className="text-gray-700 font-medium">Status:</span>
          <div className="flex space-x-2">
            {['', 'pending', 'approved', 'rejected'].map((status) => (
              <button
                key={status}
                onClick={() => setStatusFilter(status)}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  statusFilter === status
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {status === '' ? 'All' : status.charAt(0).toUpperCase() + status.slice(1)}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Reviews List */}
      {loading ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-4 border-b-4 border-green-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your reviews...</p>
        </div>
      ) : reviews.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <p className="text-gray-600 text-lg">No reviews found.</p>
          <p className="text-gray-500 text-sm mt-2">
            {statusFilter ? `No ${statusFilter} reviews yet.` : 'Start reviewing queries to build your expertise!'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {reviews.map((review) => (
            <div
              key={review.review_id}
              className="bg-white rounded-xl shadow-md hover:shadow-lg transition-shadow p-6 cursor-pointer"
              onClick={() => setSelectedReview(selectedReview === review.review_id ? null : review.review_id)}
            >
              {/* Header */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    {getStatusBadge(review.status)}
                    <div className="flex items-center space-x-1">
                      {getRatingStars(review.rating_given)}
                    </div>
                  </div>
                  <p className="text-sm text-gray-500">
                    Reviewed on {new Date(review.reviewed_at).toLocaleDateString()}
                  </p>
                </div>
              </div>

              {/* Original Query */}
              <div className="mb-4">
                <h4 className="text-sm font-semibold text-gray-700 mb-1">Original Query:</h4>
                <p className="text-sm text-gray-600 line-clamp-2 font-malayalam">{review.original_query}</p>
              </div>

              {/* Expert Response Preview */}
              <div className="mb-4">
                <h4 className="text-sm font-semibold text-gray-700 mb-1">Your Response:</h4>
                <p className="text-sm text-gray-600 line-clamp-3 font-malayalam">{review.expert_response}</p>
              </div>

              {/* Improvements */}
              {review.improvements_suggested && review.improvements_suggested.length > 0 && (
                <div className="mb-4">
                  <h4 className="text-sm font-semibold text-gray-700 mb-2">Improvements:</h4>
                  <div className="flex flex-wrap gap-2">
                    {review.improvements_suggested.map((improvement, idx) => (
                      <span
                        key={idx}
                        className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs"
                      >
                        {improvement}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Knowledge Base Flag */}
              {review.approved_for_knowledge_base && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <span className="inline-flex items-center space-x-1 text-sm text-green-700">
                    <CheckCircle className="w-4 h-4" />
                    <span>Recommended for knowledge base</span>
                  </span>
                </div>
              )}

              {/* Expanded Details */}
              {selectedReview === review.review_id && (
                <div className="mt-4 pt-4 border-t border-gray-200 space-y-3">
                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-1">Full Expert Response:</h4>
                    <p className="text-sm text-gray-600 whitespace-pre-wrap font-malayalam">{review.expert_response}</p>
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-1">Original AI Response:</h4>
                    <p className="text-sm text-gray-500 whitespace-pre-wrap font-malayalam">{review.ai_response}</p>
                  </div>
                </div>
              )}

              {/* Click to expand */}
              <button className="text-xs text-green-600 hover:text-green-700 mt-2">
                {selectedReview === review.review_id ? 'Click to collapse' : 'Click to expand'}
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Stats Summary */}
      {!loading && reviews.length > 0 && (
        <div className="bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Review Statistics</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-3xl font-bold text-green-600">{reviews.length}</p>
              <p className="text-sm text-gray-600">Total Reviews</p>
            </div>
            <div className="text-center">
              <p className="text-3xl font-bold text-yellow-600">
                {reviews.filter(r => r.status === 'pending').length}
              </p>
              <p className="text-sm text-gray-600">Pending</p>
            </div>
            <div className="text-center">
              <p className="text-3xl font-bold text-green-600">
                {reviews.filter(r => r.status === 'approved').length}
              </p>
              <p className="text-sm text-gray-600">Approved</p>
            </div>
            <div className="text-center">
              <p className="text-3xl font-bold text-blue-600">
                {reviews.filter(r => r.approved_for_knowledge_base).length}
              </p>
              <p className="text-sm text-gray-600">In Knowledge Base</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default MyReviews;