import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { X, Save, Plus, Trash2 } from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function KnowledgeEditor({ entry, onClose }) {
  const [formData, setFormData] = useState({
    category: '',
    crop: '',
    topic: '',
    malayalam_name: '',
    symptoms: [''],
    treatments: {
      organic: [''],
      chemical: ['']
    },
    cost_range: '',
    season_specific: {
      monsoon: '',
      summer: '',
      winter: ''
    },
    district_specific: {},
    status: 'draft'
  });

  const [loading, setLoading] = useState(false);
  const [districtInput, setDistrictInput] = useState({ district: '', advice: '' });

  const categories = ['pest', 'disease', 'fertilizer', 'irrigation', 'general'];
  const crops = ['Coconut', 'Rubber', 'Pepper', 'Banana', 'Rice', 'Vegetables'];
  const statuses = ['draft', 'approved'];
  const districts = ['Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha', 'Kottayam', 'Idukki', 
                     'Ernakulam', 'Thrissur', 'Palakkad', 'Malappuram', 'Kozhikode', 'Wayanad', 'Kannur', 'Kasaragod'];

  useEffect(() => {
    if (entry) {
      setFormData({
        category: entry.category || '',
        crop: entry.crop || '',
        topic: entry.topic || '',
        malayalam_name: entry.malayalam_name || '',
        symptoms: entry.symptoms && entry.symptoms.length > 0 ? entry.symptoms : [''],
        treatments: {
          organic: entry.treatments?.organic && entry.treatments.organic.length > 0 ? entry.treatments.organic : [''],
          chemical: entry.treatments?.chemical && entry.treatments.chemical.length > 0 ? entry.treatments.chemical : ['']
        },
        cost_range: entry.cost_range || '',
        season_specific: {
          monsoon: entry.season_specific?.monsoon || '',
          summer: entry.season_specific?.summer || '',
          winter: entry.season_specific?.winter || ''
        },
        district_specific: entry.district_specific || {},
        status: entry.status || 'draft'
      });
    }
  }, [entry]);

  const handleChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
  };

  const handleArrayChange = (field, index, value) => {
    const newArray = [...formData[field]];
    newArray[index] = value;
    setFormData({ ...formData, [field]: newArray });
  };

  const addArrayItem = (field) => {
    setFormData({ ...formData, [field]: [...formData[field], ''] });
  };

  const removeArrayItem = (field, index) => {
    const newArray = formData[field].filter((_, i) => i !== index);
    setFormData({ ...formData, [field]: newArray.length > 0 ? newArray : [''] });
  };

  const handleTreatmentChange = (type, index, value) => {
    const newTreatments = { ...formData.treatments };
    newTreatments[type][index] = value;
    setFormData({ ...formData, treatments: newTreatments });
  };

  const addTreatment = (type) => {
    const newTreatments = { ...formData.treatments };
    newTreatments[type] = [...newTreatments[type], ''];
    setFormData({ ...formData, treatments: newTreatments });
  };

  const removeTreatment = (type, index) => {
    const newTreatments = { ...formData.treatments };
    newTreatments[type] = newTreatments[type].filter((_, i) => i !== index);
    if (newTreatments[type].length === 0) {
      newTreatments[type] = [''];
    }
    setFormData({ ...formData, treatments: newTreatments });
  };

  const handleSeasonChange = (season, value) => {
    setFormData({
      ...formData,
      season_specific: { ...formData.season_specific, [season]: value }
    });
  };

  const addDistrictAdvice = () => {
    if (districtInput.district && districtInput.advice) {
      setFormData({
        ...formData,
        district_specific: {
          ...formData.district_specific,
          [districtInput.district]: districtInput.advice
        }
      });
      setDistrictInput({ district: '', advice: '' });
    }
  };

  const removeDistrictAdvice = (district) => {
    const newDistrictSpecific = { ...formData.district_specific };
    delete newDistrictSpecific[district];
    setFormData({ ...formData, district_specific: newDistrictSpecific });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!formData.category || !formData.crop || !formData.topic) {
      alert('Please fill in all required fields (Category, Crop, Topic)');
      return;
    }

    // Clean up empty array items
    const cleanedData = {
      ...formData,
      symptoms: formData.symptoms.filter(s => s.trim()),
      treatments: {
        organic: formData.treatments.organic.filter(t => t.trim()),
        chemical: formData.treatments.chemical.filter(t => t.trim())
      }
    };

    try {
      setLoading(true);
      
      if (entry) {
        // Update existing entry
        await axios.put(`${API_URL}/api/knowledge/entry/${entry.entry_id}`, cleanedData);
        alert('Knowledge entry updated successfully!');
      } else {
        // Create new entry
        await axios.post(`${API_URL}/api/knowledge/entry`, cleanedData);
        alert('Knowledge entry created successfully!');
      }
      
      onClose(true); // true = refresh the list
    } catch (error) {
      console.error('Error saving knowledge entry:', error);
      alert('Failed to save knowledge entry. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg">
      {/* Header */}
      <div className="bg-green-600 text-white px-6 py-4 rounded-t-xl flex items-center justify-between">
        <h2 className="text-xl font-bold">
          {entry ? 'Edit Knowledge Entry' : 'Create New Knowledge Entry'}
        </h2>
        <button
          onClick={() => onClose(false)}
          className="text-white hover:bg-white/20 p-2 rounded-lg transition-colors"
        >
          <X className="w-6 h-6" />
        </button>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} className="p-6 space-y-6 max-h-[calc(100vh-200px)] overflow-y-auto">
        {/* Basic Information */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Basic Information</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Category <span className="text-red-500">*</span>
              </label>
              <select
                value={formData.category}
                onChange={(e) => handleChange('category', e.target.value)}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              >
                <option value="">Select Category</option>
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat.charAt(0).toUpperCase() + cat.slice(1)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Crop <span className="text-red-500">*</span>
              </label>
              <select
                value={formData.crop}
                onChange={(e) => handleChange('crop', e.target.value)}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              >
                <option value="">Select Crop</option>
                {crops.map((crop) => (
                  <option key={crop} value={crop}>{crop}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Topic (English) <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={formData.topic}
              onChange={(e) => handleChange('topic', e.target.value)}
              required
              placeholder="e.g., Red Palm Weevil"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Malayalam Name (Optional)
            </label>
            <input
              type="text"
              value={formData.malayalam_name}
              onChange={(e) => handleChange('malayalam_name', e.target.value)}
              placeholder="e.g., ചെങ്കണ്ണൻ"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent font-malayalam"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Cost Range</label>
            <input
              type="text"
              value={formData.cost_range}
              onChange={(e) => handleChange('cost_range', e.target.value)}
              placeholder="e.g., ₹200-500"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select
              value={formData.status}
              onChange={(e) => handleChange('status', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            >
              {statuses.map((status) => (
                <option key={status} value={status}>
                  {status.charAt(0).toUpperCase() + status.slice(1)}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Symptoms */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Symptoms</h3>
          {formData.symptoms.map((symptom, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                value={symptom}
                onChange={(e) => handleArrayChange('symptoms', index, e.target.value)}
                placeholder={`Symptom ${index + 1}`}
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
              <button
                type="button"
                onClick={() => removeArrayItem('symptoms', index)}
                className="text-red-600 hover:text-red-700 p-2"
              >
                <Trash2 className="w-5 h-5" />
              </button>
            </div>
          ))}
          <button
            type="button"
            onClick={() => addArrayItem('symptoms')}
            className="flex items-center space-x-1 text-green-600 hover:text-green-700"
          >
            <Plus className="w-4 h-4" />
            <span>Add Symptom</span>
          </button>
        </div>

        {/* Treatments */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Treatments</h3>
          
          {/* Organic Treatments */}
          <div>
            <h4 className="font-medium text-gray-700 mb-2">Organic Treatments</h4>
            {formData.treatments.organic.map((treatment, index) => (
              <div key={index} className="flex gap-2 mb-2">
                <input
                  type="text"
                  value={treatment}
                  onChange={(e) => handleTreatmentChange('organic', index, e.target.value)}
                  placeholder={`Organic treatment ${index + 1}`}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                />
                <button
                  type="button"
                  onClick={() => removeTreatment('organic', index)}
                  className="text-red-600 hover:text-red-700 p-2"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              </div>
            ))}
            <button
              type="button"
              onClick={() => addTreatment('organic')}
              className="flex items-center space-x-1 text-green-600 hover:text-green-700"
            >
              <Plus className="w-4 h-4" />
              <span>Add Organic Treatment</span>
            </button>
          </div>

          {/* Chemical Treatments */}
          <div>
            <h4 className="font-medium text-gray-700 mb-2">Chemical Treatments</h4>
            {formData.treatments.chemical.map((treatment, index) => (
              <div key={index} className="flex gap-2 mb-2">
                <input
                  type="text"
                  value={treatment}
                  onChange={(e) => handleTreatmentChange('chemical', index, e.target.value)}
                  placeholder={`Chemical treatment ${index + 1}`}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                />
                <button
                  type="button"
                  onClick={() => removeTreatment('chemical', index)}
                  className="text-red-600 hover:text-red-700 p-2"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              </div>
            ))}
            <button
              type="button"
              onClick={() => addTreatment('chemical')}
              className="flex items-center space-x-1 text-green-600 hover:text-green-700"
            >
              <Plus className="w-4 h-4" />
              <span>Add Chemical Treatment</span>
            </button>
          </div>
        </div>

        {/* Season Specific Advice */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Season-Specific Advice</h3>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Monsoon</label>
            <textarea
              value={formData.season_specific.monsoon}
              onChange={(e) => handleSeasonChange('monsoon', e.target.value)}
              rows="2"
              placeholder="Advice specific to monsoon season"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Summer</label>
            <textarea
              value={formData.season_specific.summer}
              onChange={(e) => handleSeasonChange('summer', e.target.value)}
              rows="2"
              placeholder="Advice specific to summer season"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Winter</label>
            <textarea
              value={formData.season_specific.winter}
              onChange={(e) => handleSeasonChange('winter', e.target.value)}
              rows="2"
              placeholder="Advice specific to winter season"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>
        </div>

        {/* District Specific Advice */}
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">District-Specific Advice</h3>
          
          {/* Add District Advice */}
          <div className="flex gap-2">
            <select
              value={districtInput.district}
              onChange={(e) => setDistrictInput({ ...districtInput, district: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            >
              <option value="">Select District</option>
              {districts.map((district) => (
                <option key={district} value={district}>{district}</option>
              ))}
            </select>
            <input
              type="text"
              value={districtInput.advice}
              onChange={(e) => setDistrictInput({ ...districtInput, advice: e.target.value })}
              placeholder="District-specific advice"
              className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
            <button
              type="button"
              onClick={addDistrictAdvice}
              className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors"
            >
              <Plus className="w-5 h-5" />
            </button>
          </div>

          {/* Display Added District Advice */}
          {Object.keys(formData.district_specific).length > 0 && (
            <div className="space-y-2">
              {Object.entries(formData.district_specific).map(([district, advice]) => (
                <div key={district} className="flex items-center gap-2 bg-gray-50 p-3 rounded-lg">
                  <span className="font-medium text-gray-700">{district}:</span>
                  <span className="flex-1 text-gray-600">{advice}</span>
                  <button
                    type="button"
                    onClick={() => removeDistrictAdvice(district)}
                    className="text-red-600 hover:text-red-700"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-end space-x-4 pt-6 border-t">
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
            <Save className="w-5 h-5" />
            <span>{loading ? 'Saving...' : entry ? 'Update Entry' : 'Create Entry'}</span>
          </button>
        </div>
      </form>
    </div>
  );
}

export default KnowledgeEditor;
