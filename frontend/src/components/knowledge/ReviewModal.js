import React, { useState } from 'react';
import axios from 'axios';
import { X, Send, Star } from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function ReviewModal({ query, onClose }) {
  const [expertResponse, setExpertResponse] = useState('');
  const [expertName, setExpertName] = useState('Agricultural Expert');
  const [rating, setRating] = useState(5);
  const [improvements, setImprovements] = useState({
    addCost: false,
    addOrganic: false,
    addMalayalam: false,
    moreDetails: false,
    addToKnowledge: false
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!expertResponse.trim()) {
      alert('Please provide an expert response');
      return;
    }

    const improvementsList = [];
    if (improvements.addCost) improvementsList.push('Add cost estimates');
    if (improvements.addOrganic) improvementsList.push('Include organic alternatives');
    if (improvements.addMalayalam) improvementsList.push('Add Malayalam translation');
    if (improvements.moreDetails) improvementsList.push('More detailed steps');
    if (improvements.addToKnowledge) improvementsList.push('Add to knowledge base');

    try {
      setLoading(true);

      const reviewData = {
        query_id: query.query_id,
        expert_response: expertResponse,
        expert_name: expertName,
        rating_given: rating,
        improvements_suggested: improvementsList,
        approved_for_knowledge_base: improvements.addToKnowledge
      };

      await axios.post(`${API_URL}/api/knowledge/expert-response`, reviewData);
      alert('Expert review submitted successfully!');
      onClose(true); // true = refresh the queue
    } catch (error) {
      console.error('Error submitting expert review:', error);
      alert('Failed to submit review. Please try again.');
      setLoading(false);
    }
  };

  const getRatingStars = (currentRating) => {
    return Array(5).fill(0).map((_, i) => (
      <Star
        key={i}
        onClick={() => setRating(i + 1)}
        className={`w-6 h-6 cursor-pointer transition-colors ${
          i < currentRating ? 'fill-yellow-400 text-yellow-400' : 'text-gray-300 hover:text-yellow-200'
        }`}
      />
    ));
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="bg-green-600 text-white px-6 py-4 flex items-center justify-between">
          <h2 className="text-xl font-bold">Expert Review</h2>
          <button
            onClick={() => onClose(false)}
            className="text-white hover:bg-white/20 p-2 rounded-lg transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-80px)]">
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Original Query */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-2">Original Query</h3>
              <p className="text-gray-700 font-malayalam">{query.query}</p>
              
              <div className="mt-3 flex flex-wrap gap-2">
                {query.context?.location && (
                  <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-sm">
                    📍 {query.context.location}
                  </span>
                )}
                {query.context?.crop && (
                  <span className="px-2 py-1 bg-green-100 text-green-700 rounded text-sm">
                    🌿 {query.context.crop}
                  </span>
                )}
                {query.context?.season && (
                  <span className="px-2 py-1 bg-yellow-100 text-yellow-700 rounded text-sm">
                    ☀️ {query.context.season}
                  </span>
                )}
                <span className="px-2 py-1 bg-purple-100 text-purple-700 rounded text-sm">
                  {query.language}
                </span>
              </div>
            </div>

            {/* AI Response */}
            <div className="bg-red-50 rounded-lg p-4 border-l-4 border-red-400">
              <h3 className="font-semibold text-red-900 mb-2">AI Response (Low Rated: {query.rating}⭐)</h3>
              <p className="text-gray-700 font-malayalam whitespace-pre-wrap">{query.response}</p>
              {query.feedback_comment && (
                <div className="mt-3 pt-3 border-t border-red-200">
                  <p className="text-sm text-red-700">
                    <span className="font-semibold">User Feedback:</span> {query.feedback_comment}
                  </p>
                </div>
              )}
            </div>

            {/* Expert Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Your Name (Optional)
              </label>
              <input
                type="text"
                value={expertName}
                onChange={(e) => setExpertName(e.target.value)}
                placeholder="Dr. Agricultural Expert"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
            </div>

            {/* Expert Response */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Your Expert Response <span className="text-red-500">*</span>
              </label>
              <textarea
                value={expertResponse}
                onChange={(e) => setExpertResponse(e.target.value)}
                required
                rows="8"
                placeholder="Provide a detailed, accurate response based on your agricultural expertise...\n\nInclude:\n- Clear diagnosis\n- Step-by-step treatment\n- Cost estimates\n- Organic alternatives\n- Prevention tips"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent font-malayalam"
              />
            </div>

            {/* Rating */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Rate Your Response Quality
              </label>
              <div className="flex items-center space-x-2">
                {getRatingStars(rating)}
                <span className="ml-2 text-gray-700 font-semibold">{rating} / 5</span>
              </div>
            </div>

            {/* Improvements Suggested */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Improvements Made (Check all that apply)
              </label>
              <div className="space-y-2">
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={improvements.addCost}
                    onChange={(e) => setImprovements({ ...improvements, addCost: e.target.checked })}
                    className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
                  />
                  <span className="text-gray-700">Added cost estimates</span>
                </label>
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={improvements.addOrganic}
                    onChange={(e) => setImprovements({ ...improvements, addOrganic: e.target.checked })}
                    className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
                  />
                  <span className="text-gray-700">Included organic alternatives</span>
                </label>
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={improvements.addMalayalam}
                    onChange={(e) => setImprovements({ ...improvements, addMalayalam: e.target.checked })}
                    className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
                  />
                  <span className="text-gray-700">Added Malayalam translation</span>
                </label>
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={improvements.moreDetails}
                    onChange={(e) => setImprovements({ ...improvements, moreDetails: e.target.checked })}
                    className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
                  />
                  <span className="text-gray-700">Provided more detailed steps</span>
                </label>
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={improvements.addToKnowledge}
                    onChange={(e) => setImprovements({ ...improvements, addToKnowledge: e.target.checked })}
                    className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
                  />
                  <span className="text-gray-700 font-semibold">Add this to knowledge base</span>
                </label>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center justify-end space-x-4 pt-4 border-t">
              <button
                type="button"
                onClick={() => onClose(false)}
                className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-6 py-2 rounded-lg transition-colors disabled:bg-gray-400"
              >
                <Send className="w-5 h-5" />
                <span>{loading ? 'Submitting...' : 'Submit Review'}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default ReviewModal;