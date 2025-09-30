import React from 'react';
import { MessageCircle } from 'lucide-react';

function CommonQueries({ commonQueries }) {
  if (!commonQueries || !commonQueries.common_queries || commonQueries.common_queries.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h2 className="text-xl font-bold text-gray-800 mb-4">💬 Common Queries (Top 10)</h2>
        <div className="text-gray-500 text-center py-12">
          <MessageCircle className="w-12 h-12 mx-auto mb-2 opacity-50" />
          <p>No common queries available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-lg p-6">
      <h2 className="text-xl font-bold text-gray-800 mb-4">💬 Common Queries (Top 10)</h2>
      <div className="space-y-3">
        {commonQueries.common_queries.map((query, index) => (
          <div
            key={index}
            className="flex items-start justify-between p-4 bg-gradient-to-r from-green-50 to-white rounded-xl border border-green-100 hover:border-green-300 transition-all hover:shadow-md"
          >
            <div className="flex items-start gap-3 flex-1">
              <div className="flex items-center justify-center w-8 h-8 bg-green-600 text-white rounded-full font-bold text-sm flex-shrink-0">
                {index + 1}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-gray-800 font-medium mb-2 break-words" style={{ fontFamily: "'Noto Sans Malayalam', 'Inter', sans-serif" }}>
                  {query.query}
                </p>
                <div className="flex items-center gap-3 flex-wrap">
                  <span className="text-xs text-gray-600 bg-gray-100 px-2 py-1 rounded-full">
                    {query.language === 'malayalam' ? '🇮🇳 Malayalam' : '🇬🇧 English'}
                  </span>
                  {query.avg_rating && (
                    <span className="text-xs text-gray-600 flex items-center gap-1">
                      <span className="text-yellow-500">⭐</span>
                      {query.avg_rating.toFixed(2)}
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div className="flex-shrink-0 ml-4">
              <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm font-bold">
                {query.count}x
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default CommonQueries;
