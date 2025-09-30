import React from 'react';
import { X, Clock, User } from 'lucide-react';

function VersionHistory({ entry, versions, onClose }) {
  return (
    <div className="bg-white rounded-xl shadow-lg">
      {/* Header */}
      <div className="bg-green-600 text-white px-6 py-4 rounded-t-xl flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold">Version History</h2>
          <p className="text-green-100 text-sm mt-1">{entry.topic}</p>
        </div>
        <button
          onClick={onClose}
          className="text-white hover:bg-white/20 p-2 rounded-lg transition-colors"
        >
          <X className="w-6 h-6" />
        </button>
      </div>

      {/* Content */}
      <div className="p-6">
        {versions.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p>No version history available.</p>
            <p className="text-sm mt-2">This is the original version.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {/* Current Version */}
            <div className="bg-green-50 border-2 border-green-500 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-green-700">Current Version (v{entry.version})</span>
                <span className="text-sm text-green-600">{new Date(entry.updated_at).toLocaleString()}</span>
              </div>
              <div className="text-sm text-gray-700">
                <span className="font-medium">Status:</span> {entry.status}
              </div>
            </div>

            {/* Previous Versions */}
            {versions.map((version, index) => (
              <div key={version.version_id} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center space-x-2">
                    <div className="bg-gray-200 text-gray-700 px-3 py-1 rounded font-semibold text-sm">
                      v{version.version_number}
                    </div>
                    {index === 0 && (
                      <span className="text-xs bg-yellow-100 text-yellow-700 px-2 py-1 rounded">
                        Previous
                      </span>
                    )}
                  </div>
                  <div className="text-right text-sm text-gray-600">
                    <div className="flex items-center space-x-1">
                      <Clock className="w-4 h-4" />
                      <span>{new Date(version.changed_at).toLocaleString()}</span>
                    </div>
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex items-center space-x-2 text-sm">
                    <User className="w-4 h-4 text-gray-500" />
                    <span className="text-gray-700">
                      <span className="font-medium">Changed by:</span> {version.changed_by}
                    </span>
                  </div>

                  {version.changes && (
                    <div className="bg-blue-50 p-3 rounded">
                      <p className="text-sm text-gray-700">
                        <span className="font-medium">Changes:</span> {version.changes}
                      </p>
                    </div>
                  )}

                  {/* Show some key changes if available */}
                  {version.previous_data && (
                    <details className="mt-2">
                      <summary className="cursor-pointer text-sm text-blue-600 hover:text-blue-700">
                        View previous data
                      </summary>
                      <div className="mt-2 bg-gray-100 p-3 rounded text-xs">
                        <div className="space-y-1">
                          {version.previous_data.topic && (
                            <div>
                              <span className="font-medium">Topic:</span> {version.previous_data.topic}
                            </div>
                          )}
                          {version.previous_data.status && (
                            <div>
                              <span className="font-medium">Status:</span> {version.previous_data.status}
                            </div>
                          )}
                          {version.previous_data.cost_range && (
                            <div>
                              <span className="font-medium">Cost:</span> {version.previous_data.cost_range}
                            </div>
                          )}
                        </div>
                      </div>
                    </details>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default VersionHistory;