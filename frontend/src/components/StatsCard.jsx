const colorClasses = {
  blue: {
    iconBg: 'bg-blue-500',
  },
  green: {
    iconBg: 'bg-green-500',
  },
  purple: {
    iconBg: 'bg-purple-500',
  },
  orange: {
    iconBg: 'bg-orange-500',
  },
};

export default function StatsCard({ title, value, icon: Icon, color = 'blue' }) {
  const colors = colorClasses[color];

  return (
    <div className="bg-white rounded-lg shadow p-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-600 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
        </div>
        <div className={`${colors.iconBg} p-3 rounded-lg`}>
          <Icon className="h-6 w-6 text-white" />
        </div>
      </div>
    </div>
  );
}


