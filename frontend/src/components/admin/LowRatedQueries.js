import React, { useState } from 'react';
import { AlertTriangle, Eye, X } from 'lucide-react';

function LowRatedQueries({ lowRatedQueries }) {
  const [selectedQuery, setSelectedQuery] = useState(null);

  if (!lowRatedQueries || !lowRatedQueries.low_rated_queries || lowRatedQueries.low_rated_queries.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h2 className="text-xl font-bold text-gray-800 mb-4">⚠️ Low-Rated Queries (Rating &lt; 3)</h2>
        <div className="text-gray-500 text-center py-12">
          <AlertTriangle className="w-12 h-12 mx-auto mb-2 opacity-50" />
          <p>No low-rated queries found. Great job!</p>
        </div>
      </div>
    );
  }

  const handleViewDetails = (query) => {
    setSelectedQuery(query);
  };

  const handleCloseModal = () => {
    setSelectedQuery(null);
  };

  return (
    <>
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-800">⚠️ Low-Rated Queries (Rating &lt; 3)</h2>
          <span className="text-sm text-red-600 bg-red-100 px-3 py-1 rounded-full font-semibold">
            {lowRatedQueries.low_rated_queries.length} queries need attention
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 border-gray-200">
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Query</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Rating</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Language</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Escalated</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Actions</th>
              </tr>
            </thead>
            <tbody>
              {lowRatedQueries.low_rated_queries.map((query, index) => (
                <tr key={index} className="border-b border-gray-100 hover:bg-red-50 transition-colors">
                  <td className="py-3 px-4 max-w-md">
                    <p className="truncate text-gray-800" style={{ fontFamily: "'Noto Sans Malayalam', 'Inter', sans-serif" }}>
                      {query.query}
                    </p>
                    {query.feedback_comment && (
                      <p className="text-xs text-gray-500 mt-1 italic truncate">
                        Comment: {query.feedback_comment}
                      </p>
                    )}
                  </td>
                  <td className="text-center py-3 px-4">
                    <span className="inline-flex items-center gap-1 bg-red-100 text-red-700 px-3 py-1 rounded-full font-semibold">
                      <span className="text-yellow-500">⭐</span>
                      {query.rating}
                    </span>
                  </td>
                  <td className="text-center py-3 px-4">
                    <span className="text-xs text-gray-600 bg-gray-100 px-2 py-1 rounded-full">
                      {query.language === 'malayalam' ? '🇮🇳 ML' : '🇬🇧 EN'}
                    </span>
                  </td>
                  <td className="text-center py-3 px-4">
                    {query.escalated ? (
                      <span className="bg-orange-100 text-orange-700 px-3 py-1 rounded-full text-xs font-semibold">
                        Yes
                      </span>
                    ) : (
                      <span className="bg-gray-100 text-gray-600 px-3 py-1 rounded-full text-xs font-semibold">
                        No
                      </span>
                    )}
                  </td>
                  <td className="text-center py-3 px-4">
                    <button
                      onClick={() => handleViewDetails(query)}
                      className="inline-flex items-center gap-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors text-sm font-semibold"
                    >
                      <Eye className="w-4 h-4" />
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal for Query Details */}
      {selectedQuery && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b border-gray-200 p-6 flex items-center justify-between">
              <h3 className="text-2xl font-bold text-gray-800">Query Details</h3>
              <button
                onClick={handleCloseModal}
                className="text-gray-500 hover:text-gray-700 transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>
            <div className="p-6 space-y-6">
              {/* Query */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">User Query:</label>
                <p className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-gray-800" style={{ fontFamily: "'Noto Sans Malayalam', 'Inter', sans-serif" }}>
                  {selectedQuery.query}
                </p>
              </div>

              {/* Response */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">AI Response:</label>
                <p className="bg-green-50 border border-green-200 rounded-lg p-4 text-gray-800 whitespace-pre-wrap" style={{ fontFamily: "'Noto Sans Malayalam', 'Inter', sans-serif" }}>
                  {selectedQuery.response || 'No response available'}
                </p>
              </div>

              {/* Metadata */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Rating:</label>
                  <p className="flex items-center gap-1 text-lg">
                    <span className="text-yellow-500">⭐</span>
                    <span className="font-bold text-red-600">{selectedQuery.rating}/5</span>
                  </p>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Language:</label>
                  <p className="text-gray-800">
                    {selectedQuery.language === 'malayalam' ? '🇮🇳 Malayalam' : '🇬🇧 English'}
                  </p>
                </div>
                {selectedQuery.location && (
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Location:</label>
                    <p className="text-gray-800">{selectedQuery.location}</p>
                  </div>
                )}
                {selectedQuery.crop && (
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Crop:</label>
                    <p className="text-gray-800">{selectedQuery.crop}</p>
                  </div>
                )}
              </div>

              {/* Feedback Comment */}
              {selectedQuery.feedback_comment && (
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">User Feedback:</label>
                  <p className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-gray-800 italic">
                    "{selectedQuery.feedback_comment}"
                  </p>
                </div>
              )}

              {/* Escalation Status */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Escalation Status:</label>
                <p>
                  {selectedQuery.escalated ? (
                    <span className="bg-orange-100 text-orange-700 px-4 py-2 rounded-lg font-semibold">
                      ⚠️ Escalated to Expert
                    </span>
                  ) : (
                    <span className="bg-gray-100 text-gray-600 px-4 py-2 rounded-lg font-semibold">
                      Not Escalated
                    </span>
                  )}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export default LowRatedQueries;
