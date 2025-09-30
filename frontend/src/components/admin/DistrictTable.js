import React from 'react';
import { MapPin } from 'lucide-react';

function DistrictTable({ districtData }) {
  if (!districtData || !districtData.districts || districtData.districts.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h2 className="text-xl font-bold text-gray-800 mb-4">📍 District-Wise Analytics</h2>
        <div className="text-gray-500 text-center py-12">
          <MapPin className="w-12 h-12 mx-auto mb-2 opacity-50" />
          <p>No district data available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-lg p-6">
      <h2 className="text-xl font-bold text-gray-800 mb-4">📍 District-Wise Analytics</h2>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b-2 border-gray-200">
              <th className="text-left py-3 px-4 font-semibold text-gray-700">District</th>
              <th className="text-center py-3 px-4 font-semibold text-gray-700">Queries</th>
              <th className="text-center py-3 px-4 font-semibold text-gray-700">Avg Rating</th>
              <th className="text-center py-3 px-4 font-semibold text-gray-700">Escalation %</th>
            </tr>
          </thead>
          <tbody>
            {districtData.districts.slice(0, 10).map((district, index) => (
              <tr key={index} className="border-b border-gray-100 hover:bg-green-50 transition-colors">
                <td className="py-3 px-4">
                  <div className="flex items-center gap-2">
                    <MapPin className="w-4 h-4 text-green-600" />
                    <span className="font-medium text-gray-800">{district.district}</span>
                  </div>
                </td>
                <td className="text-center py-3 px-4">
                  <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm font-semibold">
                    {district.total_queries}
                  </span>
                </td>
                <td className="text-center py-3 px-4">
                  <span className="flex items-center justify-center gap-1">
                    <span className="text-yellow-500">⭐</span>
                    <span className="font-semibold text-gray-700">
                      {district.avg_rating ? district.avg_rating.toFixed(2) : 'N/A'}
                    </span>
                  </span>
                </td>
                <td className="text-center py-3 px-4">
                  <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                    district.escalation_rate > 10
                      ? 'bg-red-100 text-red-700'
                      : district.escalation_rate > 5
                      ? 'bg-yellow-100 text-yellow-700'
                      : 'bg-green-100 text-green-700'
                  }`}>
                    {district.escalation_rate ? district.escalation_rate.toFixed(1) : 0}%
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default DistrictTable;
