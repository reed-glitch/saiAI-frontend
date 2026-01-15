import React, { useState } from 'react';
import { User, Mail, Calendar, Clock, Search, FileVideo, Settings, LogOut, Brain, TrendingUp, Eye, Download, Star, Bell, Shield, CreditCard, HardDrive, Zap } from 'lucide-react';

export function DashboardPage() {
  const [activeTab, setActiveTab] = useState('overview');
  const [user] = useState({
    name: 'Demo User',
    email: 'demo@saiAI.app',
    avatar: null,
    joinDate: '2024-01-01',
    plan: 'Pro',
    searches: 156,
    uploads: 12,
    scenes: 2340
  });

  const [recentSearches] = useState([
    { id: 1, query: 'mountain sunset scene', results: 45, date: '2 hours ago', saved: true },
    { id: 2, query: 'car chase downtown', results: 23, date: '5 hours ago', saved: false },
    { id: 3, query: 'dialogue face close-up', results: 67, date: '1 day ago', saved: true },
    { id: 4, query: 'ocean waves crashing', results: 89, date: '2 days ago', saved: false }
  ]);

  const [savedScenes] = useState([
    { id: 1, title: 'Opening Credits', video: 'adventure.mp4', timestamp: '00:01:23', similarity: 0.95, date: '2024-01-10' },
    { id: 2, title: 'Key Revelation', video: 'drama.mp4', timestamp: '01:34:56', similarity: 0.92, date: '2024-01-09' },
    { id: 3, title: 'Final Fight', video: 'action.mp4', timestamp: '02:15:30', similarity: 0.88, date: '2024-01-08' }
  ]);

  const tabs = [
    { id: 'overview', label: 'Overview', icon: Brain },
    { id: 'searches', label: 'Search History', icon: Search },
    { id: 'saved', label: 'Saved Scenes', icon: Star },
    { id: 'settings', label: 'Settings', icon: Settings }
  ];

  const OverviewTab = () => (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600/20 rounded-lg flex items-center justify-center">
              <Search className="w-5 h-5 text-blue-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{user.searches}</p>
              <p className="text-sm text-gray-400">Total Searches</p>
            </div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-green-600/20 rounded-lg flex items-center justify-center">
              <FileVideo className="w-5 h-5 text-green-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{user.uploads}</p>
              <p className="text-sm text-gray-400">Videos Uploaded</p>
            </div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-purple-600/20 rounded-lg flex items-center justify-center">
              <Brain className="w-5 h-5 text-purple-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{user.scenes.toLocaleString()}</p>
              <p className="text-sm text-gray-400">Scenes Found</p>
            </div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-yellow-600/20 rounded-lg flex items-center justify-center">
              <HardDrive className="w-5 h-5 text-yellow-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">7.2 GB</p>
              <p className="text-sm text-gray-400">Storage Used</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-gray-800 rounded-xl border border-gray-700">
        <div className="p-4 border-b border-gray-700">
          <h3 className="font-semibold">Recent Activity</h3>
        </div>
        <div className="divide-y divide-gray-700">
          {recentSearches.slice(0, 3).map((search) => (
            <div key={search.id} className="p-4 flex items-center justify-between hover:bg-gray-700/50">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-blue-600/20 rounded-lg flex items-center justify-center">
                  <Search className="w-4 h-4 text-blue-400" />
                </div>
                <div>
                  <p className="font-medium text-white">{search.query}</p>
                  <p className="text-sm text-gray-400">{search.results} results • {search.date}</p>
                </div>
              </div>
              <button className="p-2 hover:bg-gray-700 rounded-lg transition-colors">
                <Eye className="w-5 h-5 text-gray-400" />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <button className="bg-gray-800 rounded-xl p-4 border border-gray-700 hover:border-blue-500 transition-colors text-center">
          <Upload className="w-8 h-8 text-blue-400 mx-auto mb-2" />
          <p className="font-medium text-white">Upload Video</p>
        </button>
        <button className="bg-gray-800 rounded-xl p-4 border border-gray-700 hover:border-green-500 transition-colors text-center">
          <Search className="w-8 h-8 text-green-400 mx-auto mb-2" />
          <p className="font-medium text-white">New Search</p>
        </button>
        <button className="bg-gray-800 rounded-xl p-4 border border-gray-700 hover:border-purple-500 transition-colors text-center">
          <Star className="w-8 h-8 text-purple-400 mx-auto mb-2" />
          <p className="font-medium text-white">Saved Scenes</p>
        </button>
        <button className="bg-gray-800 rounded-xl p-4 border border-gray-700 hover:border-yellow-500 transition-colors text-center">
          <Settings className="w-8 h-8 text-yellow-400 mx-auto mb-2" />
          <p className="font-medium text-white">Settings</p>
        </button>
      </div>
    </div>
  );

  const SearchesTab = () => (
    <div className="bg-gray-800 rounded-xl border border-gray-700">
      <div className="p-4 border-b border-gray-700 flex items-center justify-between">
        <h3 className="font-semibold">Search History</h3>
        <button className="text-blue-400 text-sm hover:text-blue-300">Clear All</button>
      </div>
      <div className="divide-y divide-gray-700">
        {recentSearches.map((search) => (
          <div key={search.id} className="p-4 flex items-center justify-between hover:bg-gray-700/50">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-blue-600/20 rounded-lg flex items-center justify-center">
                <Search className="w-4 h-4 text-blue-400" />
              </div>
              <div>
                <p className="font-medium text-white">{search.query}</p>
                <p className="text-sm text-gray-400">{search.results} results • {search.date}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {search.saved && <Star className="w-4 h-4 text-yellow-400" />}
              <button className="p-2 hover:bg-gray-700 rounded-lg">
                <Eye className="w-5 h-5 text-gray-400" />
              </button>
              <button className="p-2 hover:bg-gray-700 rounded-lg">
                <Download className="w-5 h-5 text-gray-400" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  const SavedTab = () => (
    <div className="bg-gray-800 rounded-xl border border-gray-700">
      <div className="p-4 border-b border-gray-700 flex items-center justify-between">
        <h3 className="font-semibold">Saved Scenes</h3>
        <span className="text-gray-400 text-sm">{savedScenes.length} items</span>
      </div>
      <div className="divide-y divide-gray-700">
        {savedScenes.map((scene) => (
          <div key={scene.id} className="p-4 flex items-center gap-4 hover:bg-gray-700/50">
            <div className="w-24 h-16 bg-gray-700 rounded-lg flex items-center justify-center flex-shrink-0">
              <FileVideo className="w-6 h-6 text-gray-500" />
            </div>
            <div className="flex-1">
              <p className="font-medium text-white">{scene.title}</p>
              <p className="text-sm text-gray-400">{scene.video} • {scene.timestamp}</p>
            </div>
            <div className="text-right">
              <p className="text-blue-400 font-medium">{scene.similarity}% match</p>
              <p className="text-sm text-gray-400">{scene.date}</p>
            </div>
            <button className="p-2 hover:bg-gray-700 rounded-lg">
              <Download className="w-5 h-5 text-gray-400" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );

  const SettingsTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <h3 className="font-semibold mb-4">Profile Settings</h3>
        <div className="flex items-center gap-4 mb-6">
          <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-full flex items-center justify-center">
            <User className="w-8 h-8 text-white" />
          </div>
          <div>
            <p className="font-medium text-white">{user.name}</p>
            <p className="text-sm text-gray-400">{user.email}</p>
          </div>
          <button className="ml-auto bg-gray-700 hover:bg-gray-600 px-4 py-2 rounded-lg text-sm">Change Avatar</button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">Display Name</label>
            <input type="text" defaultValue={user.name} className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-2 text-white" />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-2">Email</label>
            <input type="email" defaultValue={user.email} className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-2 text-white" />
          </div>
        </div>
        <button className="mt-4 bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg text-white">Save Changes</button>
      </div>

      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <h3 className="font-semibold mb-4">Subscription</h3>
        <div className="flex items-center justify-between p-4 bg-gray-700/50 rounded-lg">
          <div>
            <p className="font-medium text-white">Current Plan: <span className="text-blue-400">{user.plan}</span></p>
            <p className="text-sm text-gray-400">Unlimited searches, 50GB storage, priority support</p>
          </div>
          <button className="bg-purple-600 hover:bg-purple-700 px-4 py-2 rounded-lg text-white">Upgrade</button>
        </div>
      </div>

      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <h3 className="font-semibold mb-4">Preferences</h3>
        <div className="space-y-4">
          <label className="flex items-center justify-between">
            <span className="text-white">Email notifications</span>
            <input type="checkbox" defaultChecked className="w-5 h-5 rounded bg-gray-700 border-gray-600" />
          </label>
          <label className="flex items-center justify-between">
            <span className="text-white">Save search history</span>
            <input type="checkbox" defaultChecked className="w-5 h-5 rounded bg-gray-700 border-gray-600" />
          </label>
          <label className="flex items-center justify-between">
            <span className="text-white">Auto-detect scenes on upload</span>
            <input type="checkbox" defaultChecked className="w-5 h-5 rounded bg-gray-700 border-gray-600" />
          </label>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center gap-4 mb-8">
          <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-2xl flex items-center justify-center">
            <Brain className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-bold">Dashboard</h1>
            <p className="text-gray-400">Welcome back, {user.name}</p>
          </div>
        </div>

        <div className="flex flex-col lg:flex-row gap-8">
          {/* Sidebar */}
          <div className="lg:w-64 flex-shrink-0">
            <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
              <nav className="space-y-2">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                      activeTab === tab.id
                        ? 'bg-blue-600 text-white'
                        : 'text-gray-400 hover:bg-gray-700 hover:text-white'
                    }`}
                  >
                    <tab.icon className="w-5 h-5" />
                    {tab.label}
                  </button>
                ))}
              </nav>
              <div className="mt-6 pt-6 border-t border-gray-700">
                <button className="w-full flex items-center gap-3 px-4 py-3 text-red-400 hover:bg-red-900/20 rounded-lg transition-colors">
                  <LogOut className="w-5 h-5" />
                  Sign Out
                </button>
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="flex-1">
            {activeTab === 'overview' && <OverviewTab />}
            {activeTab === 'searches' && <SearchesTab />}
            {activeTab === 'saved' && <SavedTab />}
            {activeTab === 'settings' && <SettingsTab />}
          </div>
        </div>
      </div>
    </div>
  );
}

export default DashboardPage;