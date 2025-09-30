import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Plus, Search, Filter, Edit, Eye, Trash2, RefreshCw } from 'lucide-react';
import KnowledgeEditor from './KnowledgeEditor';
import KnowledgeDetail from './KnowledgeDetail';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function KnowledgeBase() {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showEditor, setShowEditor] = useState(false);
  const [showDetail, setShowDetail] = useState(false);
  const [selectedEntry, setSelectedEntry] = useState(null);
  const [filters, setFilters] = useState({
    category: '',
    crop: '',
    status: 'approved'
  });
  const [searchQuery, setSearchQuery] = useState('');

  const categories = ['pest', 'disease', 'fertilizer', 'irrigation', 'general'];
  const crops = ['Coconut', 'Rubber', 'Pepper', 'Banana', 'Rice', 'Vegetables'];
  const statuses = ['draft', 'approved', 'archived'];

  useEffect(() => {
    fetchEntries();
  }, [filters]);

  const fetchEntries = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (filters.category) params.append('category', filters.category);
      if (filters.crop) params.append('crop', filters.crop);
      if (filters.status) params.append('status', filters.status);
      
      const response = await axios.get(`${API_URL}/api/knowledge/entries?${params.toString()}`);
      setEntries(response.data.entries || []);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching knowledge entries:', error);
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      fetchEntries();
      return;
    }

    try {
      setLoading(true);
      const params = new URLSearchParams({ q: searchQuery });
      if (filters.crop) params.append('crop', filters.crop);
      if (filters.category) params.append('category', filters.category);

      const response = await axios.get(`${API_URL}/api/knowledge/search?${params.toString()}`);
      setEntries(response.data.results || []);
      setLoading(false);
    } catch (error) {
      console.error('Error searching knowledge base:', error);
      setLoading(false);
    }
  };

  const handleCreateNew = () => {
    setSelectedEntry(null);
    setShowEditor(true);
  };

  const handleEdit = (entry) => {
    setSelectedEntry(entry);
    setShowEditor(true);
  };

  const handleView = (entry) => {
    setSelectedEntry(entry);
    setShowDetail(true);
  };

  const handleDelete = async (entry) => {
    if (!window.confirm('Are you sure you want to archive this knowledge entry?')) {
      return;
    }

    try {
      await axios.delete(`${API_URL}/api/knowledge/entry/${entry.entry_id}`);
      fetchEntries();
    } catch (error) {
      console.error('Error archiving entry:', error);
      alert('Failed to archive entry. Please try again.');
    }
  };

  const handleEditorClose = (refresh = false) => {
    setShowEditor(false);
    setSelectedEntry(null);
    if (refresh) {
      fetchEntries();
    }
  };

  const handleDetailClose = () => {
    setShowDetail(false);
    setSelectedEntry(null);
  };

  if (showEditor) {
    return <KnowledgeEditor entry={selectedEntry} onClose={handleEditorClose} />;
  }

  if (showDetail) {
    return <KnowledgeDetail entry={selectedEntry} onClose={handleDetailClose} onEdit={handleEdit} />;
  }

  return (
    <div className="space-y-6">
      {/* Actions Bar */}
      <div className="bg-white rounded-xl shadow-md p-4">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0 gap-4">
          {/* Search */}
          <div className="flex-1 flex gap-2">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search knowledge base..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
            </div>
            <button
              onClick={handleSearch}
              className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors"
            >
              Search
            </button>
          </div>

          {/* Create Button */}
          <button
            onClick={handleCreateNew}
            className="flex items-center justify-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-6 py-2 rounded-lg transition-colors shadow-md"
          >
            <Plus className="w-5 h-5" />
            <span>Create Entry</span>
          </button>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-4 mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center space-x-2">
            <Filter className="w-5 h-5 text-gray-500" />
            <span className="text-gray-700 font-medium">Filters:</span>
          </div>

          <select
            value={filters.category}
            onChange={(e) => setFilters({ ...filters, category: e.target.value })}
            className="px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat.charAt(0).toUpperCase() + cat.slice(1)}
              </option>
            ))}
          </select>

          <select
            value={filters.crop}
            onChange={(e) => setFilters({ ...filters, crop: e.target.value })}
            className="px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
          >
            <option value="">All Crops</option>
            {crops.map((crop) => (
              <option key={crop} value={crop}>{crop}</option>
            ))}
          </select>

          <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            className="px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
          >
            <option value="">All Status</option>
            {statuses.map((status) => (
              <option key={status} value={status}>
                {status.charAt(0).toUpperCase() + status.slice(1)}
              </option>
            ))}
          </select>

          <button
            onClick={fetchEntries}
            className="flex items-center space-x-1 text-green-600 hover:text-green-700"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Entries List */}
      {loading ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-4 border-b-4 border-green-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading knowledge entries...</p>
        </div>
      ) : entries.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-8 text-center">
          <p className="text-gray-600 text-lg">No knowledge entries found.</p>
          <button
            onClick={handleCreateNew}
            className="mt-4 text-green-600 hover:text-green-700 font-semibold"
          >
            Create your first entry
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {entries.map((entry) => (
            <div
              key={entry.entry_id}
              className="bg-white rounded-xl shadow-md hover:shadow-lg transition-shadow p-6"
            >
              {/* Header */}
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <span className={`px-2 py-1 rounded text-xs font-semibold ${
                      entry.category === 'pest' ? 'bg-red-100 text-red-700' :
                      entry.category === 'disease' ? 'bg-orange-100 text-orange-700' :
                      entry.category === 'fertilizer' ? 'bg-green-100 text-green-700' :
                      entry.category === 'irrigation' ? 'bg-blue-100 text-blue-700' :
                      'bg-gray-100 text-gray-700'
                    }`}>
                      {entry.category}
                    </span>
                    <span className="px-2 py-1 rounded text-xs font-semibold bg-purple-100 text-purple-700">
                      {entry.crop}
                    </span>
                  </div>
                  <h3 className="text-lg font-bold text-gray-900">{entry.topic}</h3>
                  {entry.malayalam_name && (
                    <p className="text-sm text-gray-600 font-malayalam">{entry.malayalam_name}</p>
                  )}
                </div>
                <span className={`px-2 py-1 rounded text-xs font-semibold ${
                  entry.status === 'approved' ? 'bg-green-100 text-green-700' :
                  entry.status === 'draft' ? 'bg-yellow-100 text-yellow-700' :
                  'bg-gray-100 text-gray-700'
                }`}>
                  {entry.status}
                </span>
              </div>

              {/* Content Preview */}
              <div className="mb-4">
                {entry.symptoms && entry.symptoms.length > 0 && (
                  <div className="text-sm text-gray-600">
                    <span className="font-semibold">Symptoms: </span>
                    {entry.symptoms.slice(0, 2).join(', ')}
                    {entry.symptoms.length > 2 && '...'}
                  </div>
                )}
                {entry.cost_range && (
                  <div className="text-sm text-gray-600 mt-1">
                    <span className="font-semibold">Cost: </span>
                    {entry.cost_range}
                  </div>
                )}
              </div>

              {/* Actions */}
              <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                <button
                  onClick={() => handleView(entry)}
                  className="flex items-center space-x-1 text-blue-600 hover:text-blue-700"
                >
                  <Eye className="w-4 h-4" />
                  <span className="text-sm">View</span>
                </button>
                <button
                  onClick={() => handleEdit(entry)}
                  className="flex items-center space-x-1 text-green-600 hover:text-green-700"
                >
                  <Edit className="w-4 h-4" />
                  <span className="text-sm">Edit</span>
                </button>
                <button
                  onClick={() => handleDelete(entry)}
                  className="flex items-center space-x-1 text-red-600 hover:text-red-700"
                >
                  <Trash2 className="w-4 h-4" />
                  <span className="text-sm">Archive</span>
                </button>
              </div>

              {/* Footer */}
              <div className="mt-4 pt-3 border-t border-gray-100 text-xs text-gray-500">
                <div className="flex justify-between">
                  <span>Version {entry.version}</span>
                  <span>By {entry.created_by}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default KnowledgeBase;
