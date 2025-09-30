import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

function RatingChart({ feedbackSummary }) {
  if (!feedbackSummary || !feedbackSummary.rating_distribution) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h2 className="text-xl font-bold text-gray-800 mb-4">📊 Rating Distribution</h2>
        <div className="h-80 flex items-center justify-center text-gray-500">
          <p>No rating data available</p>
        </div>
      </div>
    );
  }

  // Transform data for pie chart
  const data = Object.entries(feedbackSummary.rating_distribution)
    .map(([rating, count]) => ({
      name: `${rating} Star${rating > 1 ? 's' : ''}`,
      value: count,
      rating: parseInt(rating)
    }))
    .filter(item => item.value > 0)
    .sort((a, b) => b.rating - a.rating);

  const COLORS = {
    5: '#10b981', // green
    4: '#84cc16', // lime
    3: '#eab308', // yellow
    2: '#f97316', // orange
    1: '#ef4444'  // red
  };

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 rounded-lg shadow-lg border border-gray-200">
          <p className="font-semibold text-gray-800">{payload[0].name}</p>
          <p className="text-gray-600">Count: {payload[0].value}</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-2xl shadow-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-gray-800">📊 Rating Distribution</h2>
        {feedbackSummary.total_ratings && (
          <span className="text-sm text-gray-600 bg-gray-100 px-3 py-1 rounded-full">
            Total: {feedbackSummary.total_ratings} ratings
          </span>
        )}
      </div>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              outerRadius={100}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[entry.rating] || '#94a3b8'} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default RatingChart;
