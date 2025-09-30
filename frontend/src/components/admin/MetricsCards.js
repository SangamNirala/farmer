import React from 'react';
import { TrendingUp, MessageSquare, Star, AlertCircle } from 'lucide-react';

function MetricsCards({ overview }) {
  if (!overview) return null;

  const metrics = [
    {
      title: 'Total Queries',
      value: overview.total_queries || 0,
      icon: MessageSquare,
      color: 'blue',
      bgColor: 'bg-blue-100',
      textColor: 'text-blue-700',
      iconColor: 'text-blue-600'
    },
    {
      title: 'Average Rating',
      value: overview.average_rating ? `${overview.average_rating.toFixed(2)}/5` : 'N/A',
      icon: Star,
      color: 'yellow',
      bgColor: 'bg-yellow-100',
      textColor: 'text-yellow-700',
      iconColor: 'text-yellow-600'
    },
    {
      title: 'Escalation Rate',
      value: overview.escalation_rate ? `${overview.escalation_rate.toFixed(1)}%` : '0%',
      icon: AlertCircle,
      color: 'red',
      bgColor: 'bg-red-100',
      textColor: 'text-red-700',
      iconColor: 'text-red-600'
    },
    {
      title: 'Active Sessions',
      value: overview.active_sessions || 0,
      icon: TrendingUp,
      color: 'green',
      bgColor: 'bg-green-100',
      textColor: 'text-green-700',
      iconColor: 'text-green-600'
    }
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      {metrics.map((metric, index) => (
        <div
          key={index}
          className="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow duration-300"
        >
          <div className="flex items-center justify-between mb-4">
            <div className={`p-3 rounded-xl ${metric.bgColor}`}>
              <metric.icon className={`w-6 h-6 ${metric.iconColor}`} />
            </div>
          </div>
          <h3 className="text-gray-600 text-sm font-medium mb-2">{metric.title}</h3>
          <p className={`text-3xl font-bold ${metric.textColor}`}>{metric.value}</p>
        </div>
      ))}
    </div>
  );
}

export default MetricsCards;
