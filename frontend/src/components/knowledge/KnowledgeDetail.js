import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { X, Edit, History, ChevronDown, ChevronUp } from 'lucide-react';
import VersionHistory from './VersionHistory';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function KnowledgeDetail({ entry, onClose, onEdit }) {
  const [showVersionHistory, setShowVersionHistory] = useState(false);
  const [versions, setVersions] = useState([]);
  const [expandedSections, setExpandedSections] = useState({
    symptoms: true,
    treatments: true,
    seasonal: false,
    district: false
  });

  useEffect(() => {
    if (entry) {
      fetchVersions();
    }
  }, [entry]);

  const fetchVersions = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/knowledge/versions/${entry.entry_id}`);
      setVersions(response.data.versions || []);
    } catch (error) {
      console.error('Error fetching versions:', error);
    }
  };

  const toggleSection = (section) => {
    setExpandedSections({
      ...expandedSections,
      [section]: !expandedSections[section]
    });
  };

  if (showVersionHistory) {
    return (
      <VersionHistory
        entry={entry}
        versions={versions}
        onClose={() => setShowVersionHistory(false)}
      />
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-lg">
      {/* Header */}
      <div className="bg-green-600 text-white px-6 py-4 rounded-t-xl">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <span className={`px-3 py-1 rounded text-sm font-semibold ${
                entry.category === 'pest' ? 'bg-red-500' :
                entry.category === 'disease' ? 'bg-orange-500' :
                entry.category === 'fertilizer' ? 'bg-green-500' :
                entry.category === 'irrigation' ? 'bg-blue-500' :
                'bg-gray-500'
              }`}>
                {entry.category.toUpperCase()}
              </span>
              <span className="px-3 py-1 rounded text-sm font-semibold bg-purple-500">
                {entry.crop}
              </span>
              <span className={`px-3 py-1 rounded text-sm font-semibold ${
                entry.status === 'approved' ? 'bg-green-500' :
                entry.status === 'draft' ? 'bg-yellow-500' :
                'bg-gray-500'
              }`}>
                {entry.status.toUpperCase()}
              </span>
            </div>
            <h2 className="text-2xl font-bold">{entry.topic}</h2>
            {entry.malayalam_name && (
              <p className="text-green-100 text-lg font-malayalam mt-1">{entry.malayalam_name}</p>
            )}
          </div>
          <button
            onClick={() => onClose()}
            className="text-white hover:bg-white/20 p-2 rounded-lg transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center space-x-3 mt-4 pt-4 border-t border-green-500">
          <button
            onClick={() => onEdit(entry)}
            className="flex items-center space-x-2 bg-white/10 hover:bg-white/20 px-4 py-2 rounded-lg transition-colors"
          >
            <Edit className="w-4 h-4" />
            <span>Edit Entry</span>
          </button>
          <button
            onClick={() => setShowVersionHistory(true)}
            className="flex items-center space-x-2 bg-white/10 hover:bg-white/20 px-4 py-2 rounded-lg transition-colors"
          >
            <History className="w-4 h-4" />
            <span>Version History ({versions.length})</span>
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="p-6 space-y-6 max-h-[calc(100vh-300px)] overflow-y-auto">
        {/* Basic Info */}
        <div className="bg-gray-50 rounded-lg p-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <span className="text-sm text-gray-600">Created By:</span>
              <p className="font-semibold">{entry.created_by || 'System'}</p>
            </div>
            <div>
              <span className="text-sm text-gray-600">Version:</span>
              <p className="font-semibold">{entry.version}</p>
            </div>
            <div>
              <span className="text-sm text-gray-600">Updated:</span>
              <p className="font-semibold">{new Date(entry.updated_at).toLocaleDateString()}</p>
            </div>
            {entry.cost_range && (
              <div>
                <span className="text-sm text-gray-600">Cost Range:</span>
                <p className="font-semibold text-green-600">{entry.cost_range}</p>
              </div>
            )}
          </div>
        </div>

        {/* Symptoms */}
        {entry.symptoms && entry.symptoms.length > 0 && (
          <div className="border rounded-lg">
            <button
              onClick={() => toggleSection('symptoms')}
              className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
            >
              <h3 className="text-lg font-semibold text-gray-900">Symptoms ({entry.symptoms.length})</h3>
              {expandedSections.symptoms ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>
            {expandedSections.symptoms && (
              <div className="px-4 pb-4">
                <ul className="list-disc list-inside space-y-2">
                  {entry.symptoms.map((symptom, index) => (
                    <li key={index} className="text-gray-700">{symptom}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* Treatments */}
        {(entry.treatments?.organic?.length > 0 || entry.treatments?.chemical?.length > 0) && (
          <div className="border rounded-lg">
            <button
              onClick={() => toggleSection('treatments')}
              className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
            >
              <h3 className="text-lg font-semibold text-gray-900">Treatments</h3>
              {expandedSections.treatments ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>
            {expandedSections.treatments && (
              <div className="px-4 pb-4 space-y-4">
                {entry.treatments.organic && entry.treatments.organic.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-green-700 mb-2">🌿 Organic Treatments</h4>
                    <ul className="list-disc list-inside space-y-2 ml-4">
                      {entry.treatments.organic.map((treatment, index) => (
                        <li key={index} className="text-gray-700">{treatment}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {entry.treatments.chemical && entry.treatments.chemical.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-blue-700 mb-2">⚗️ Chemical Treatments</h4>
                    <ul className="list-disc list-inside space-y-2 ml-4">
                      {entry.treatments.chemical.map((treatment, index) => (
                        <li key={index} className="text-gray-700">{treatment}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Season-Specific Advice */}
        {(entry.season_specific?.monsoon || entry.season_specific?.summer || entry.season_specific?.winter) && (
          <div className="border rounded-lg">
            <button
              onClick={() => toggleSection('seasonal')}
              className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
            >
              <h3 className="text-lg font-semibold text-gray-900">Season-Specific Advice</h3>
              {expandedSections.seasonal ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>
            {expandedSections.seasonal && (
              <div className="px-4 pb-4 space-y-3">
                {entry.season_specific.monsoon && (
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <h4 className="font-semibold text-blue-700 mb-1">🌧️ Monsoon</h4>
                    <p className="text-gray-700">{entry.season_specific.monsoon}</p>
                  </div>
                )}
                {entry.season_specific.summer && (
                  <div className="bg-yellow-50 p-3 rounded-lg">
                    <h4 className="font-semibold text-yellow-700 mb-1">☀️ Summer</h4>
                    <p className="text-gray-700">{entry.season_specific.summer}</p>
                  </div>
                )}
                {entry.season_specific.winter && (
                  <div className="bg-purple-50 p-3 rounded-lg">
                    <h4 className="font-semibold text-purple-700 mb-1">❄️ Winter</h4>
                    <p className="text-gray-700">{entry.season_specific.winter}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* District-Specific Advice */}
        {entry.district_specific && Object.keys(entry.district_specific).length > 0 && (
          <div className="border rounded-lg">
            <button
              onClick={() => toggleSection('district')}
              className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
            >
              <h3 className="text-lg font-semibold text-gray-900">
                District-Specific Advice ({Object.keys(entry.district_specific).length})
              </h3>
              {expandedSections.district ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>
            {expandedSections.district && (
              <div className="px-4 pb-4 space-y-2">
                {Object.entries(entry.district_specific).map(([district, advice]) => (
                  <div key={district} className="bg-gray-50 p-3 rounded-lg">
                    <h4 className="font-semibold text-gray-800 mb-1">📍 {district}</h4>
                    <p className="text-gray-700">{advice}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default KnowledgeDetail;