import React, { useState, useEffect } from 'react';
import { Activity, Cpu, HardDrive, MemoryStick, Network, Zap, TrendingUp, TrendingDown, Search, Clock, Users, Eye } from 'lucide-react';

export function AnalyticsPage() {
  const [metrics, setMetrics] = useState({
    cpu: 45,
    memory: 62,
    disk: 38,
    network: 125,
    searches: 1247,
    users: 156,
    avgResponseTime: 234,
    uptime: 99.9
  });

  const [searchHistory] = useState([
    { id: 1, query: 'mountain sunset', results: 45, time: '2 min ago', user: 'user_123' },
    { id: 2, query: 'car chase scene', results: 32, time: '5 min ago', user: 'user_456' },
    { id: 3, query: 'dialogue close-up', results: 67, time: '8 min ago', user: 'user_789' },
    { id: 4, query: 'battle sequence', results: 23, time: '12 min ago', user: 'user_123' },
    { id: 5, query: 'ocean waves', results: 89, time: '15 min ago', user: 'user_321' }
  ]);

  const [topSearches] = useState([
    { query: 'sunset', count: 234 },
    { query: 'mountain', count: 189 },
    { query: 'car', count: 156 },
    { query: 'dialogue', count: 134 },
    { query: 'battle', count: 98 }
  ]);

  useEffect(() => {
    const interval = setInterval(() => {
      setMetrics(prev => ({
        ...prev,
        cpu: Math.floor(Math.random() * 30) + 30,
        memory: Math.floor(Math.random() * 20) + 50,
        disk: 38,
        network: Math.floor(Math.random() * 100) + 100
      }));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const StatCard = ({ title, value, unit, icon: Icon, trend, color }) => (
    <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className={`w-12 h-12 ${color} rounded-xl flex items-center justify-center`}>
          <Icon className="w-6 h-6" />
        </div>
        {trend && (
          <div className={`flex items-center gap-1 text-sm ${trend > 0 ? 'text-green-400' : 'text-red-400'}`}>
            {trend > 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
            {Math.abs(trend)}%
          </div>
        )}
      </div>
      <p className="text-gray-400 text-sm mb-1">{title}</p>
      <p className="text-3xl font-bold">{value}<span className="text-lg text-gray-400">{unit}</span></p>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold">Performance Analytics</h1>
          <div className="flex items-center gap-2 text-green-400">
            <Activity className="w-5 h-5 animate-pulse" />
            <span className="text-sm">Live Updates</span>
          </div>
        </div>
        
        {/* System Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <StatCard title="CPU Usage" value={metrics.cpu} unit="%" icon={Cpu} color="bg-blue-600/20" />
          <StatCard title="Memory" value={metrics.memory} unit="%" icon={MemoryStick} color="bg-green-600/20" trend={-2.5} />
          <StatCard title="Disk I/O" value={metrics.disk} unit="%" icon={HardDrive} color="bg-purple-600/20" />
          <StatCard title="Network" value={metrics.network} unit=" MB/s" icon={Network} color="bg-yellow-600/20" trend={5.2} />
        </div>
        
        {/* Performance Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-blue-600/20 rounded-lg flex items-center justify-center">
                <Search className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <p className="text-gray-400 text-sm">Total Searches</p>
                <p className="text-2xl font-bold">{metrics.searches.toLocaleString()}</p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-green-600/20 rounded-lg flex items-center justify-center">
                <Users className="w-5 h-5 text-green-400" />
              </div>
              <div>
                <p className="text-gray-400 text-sm">Active Users</p>
                <p className="text-2xl font-bold">{metrics.users}</p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-purple-600/20 rounded-lg flex items-center justify-center">
                <Clock className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <p className="text-gray-400 text-sm">Avg Response</p>
                <p className="text-2xl font-bold">{metrics.avgResponseTime}<span className="text-sm text-gray-400">ms</span></p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-yellow-600/20 rounded-lg flex items-center justify-center">
                <Zap className="w-5 h-5 text-yellow-400" />
              </div>
              <div>
                <p className="text-gray-400 text-sm">Uptime</p>
                <p className="text-2xl font-bold">{metrics.uptime}<span className="text-sm text-gray-400">%</span></p>
              </div>
            </div>
          </div>
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recent Searches */}
          <div className="bg-gray-800 rounded-xl border border-gray-700">
            <div className="p-4 border-b border-gray-700">
              <h2 className="font-semibold">Recent Searches</h2>
            </div>
            <div className="divide-y divide-gray-700">
              {searchHistory.map((search) => (
                <div key={search.id} className="p-4 flex items-center justify-between hover:bg-gray-700/50 transition-colors">
                  <div>
                    <p className="font-medium text-white">{search.query}</p>
                    <p className="text-sm text-gray-400">{search.results} results • {search.time}</p>
                  </div>
                  <span className="text-blue-400 text-sm">{search.user}</span>
                </div>
              ))}
            </div>
          </div>
          
          {/* Top Searches */}
          <div className="bg-gray-800 rounded-xl border border-gray-700">
            <div className="p-4 border-b border-gray-700">
              <h2 className="font-semibold">Top Search Queries</h2>
            </div>
            <div className="p-4 space-y-4">
              {topSearches.map((search, index) => (
                <div key={index}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-white">{search.query}</span>
                    <span className="text-gray-400">{search.count} searches</span>
                  </div>
                  <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-gradient-to-r from-blue-600 to-purple-600 rounded-full"
                      style={{ width: `${(search.count / topSearches[0].count) * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AnalyticsPage;