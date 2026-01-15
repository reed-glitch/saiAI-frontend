import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Search, Brain, Zap, BarChart3, Video, Home, Upload, User, LogOut, Settings } from 'lucide-react';

export function Header() {
  const location = useLocation();
  
  const isActive = (path) => location.pathname === path;
  
  const navItems = [
    { path: '/', label: 'Home', icon: Home },
    { path: '/search', label: 'Search', icon: Search },
    { path: '/upload', label: 'Upload', icon: Upload },
    { path: '/videos', label: 'Videos', icon: Video },
    { path: '/analytics', label: 'Analytics', icon: BarChart3 }
  ];
  
  return (
    <header className="bg-gray-900 border-b border-gray-800 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
              {/* Logo */}
              <div className="flex items-center space-x-3">
                  <Link to="/" className="flex items-center space-x-3">
                      <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-600 to-purple-600 flex items-center justify-center">
                          <Brain className="w-6 h-6 text-white" />
                      </div>
                      <div className="hidden sm:block">
                          <h1 className="text-xl font-bold text-white">saiAI</h1>
                          <p className="text-xs text-gray-400">Find every frame, instantly</p>
                      </div>
                  </Link>
              </div>
              
              {/* Navigation */}
              <nav className="hidden lg:flex items-center space-x-1">
                  {navItems.map((item) => (
                      <Link
                          key={item.path}
                          to={item.path}
                          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center space-x-2 ${
                              isActive(item.path) 
                                  ? 'bg-blue-600/20 text-blue-400' 
                                  : 'text-gray-300 hover:text-white hover:bg-gray-800'
                          }`}
                      >
                          <item.icon className="w-4 h-4" />
                          <span>{item.label}</span>
                      </Link>
                  ))}
              </nav>
              
              {/* Actions */}
              <div className="flex items-center space-x-3">
                  <Link 
                      to="/dashboard"
                      className={`p-2 rounded-lg transition-colors ${
                          isActive('/dashboard') ? 'bg-blue-600/20 text-blue-400' : 'text-gray-300 hover:text-white hover:bg-gray-800'
                      }`}
                  >
                      <User className="w-5 h-5" />
                  </Link>
                  <Link 
                      to="/upload"
                      className={`hidden sm:flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                          isActive('/upload') ? 'bg-blue-600 text-white' : 'bg-gray-800 text-gray-300 hover:text-white hover:bg-gray-700'
                      }`}
                  >
                      <Upload className="w-4 h-4" />
                      <span className="text-sm font-medium">Upload</span>
                  </Link>
                  <button className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors">
                      <Zap className="w-5 h-5 text-gray-300" />
                  </button>
              </div>
          </div>
      </div>
      
      {/* Mobile Navigation */}
      <div className="lg:hidden border-t border-gray-800">
          <div className="flex overflow-x-auto px-4 py-2 space-x-2">
              {navItems.map((item) => (
                  <Link
                      key={item.path}
                      to={item.path}
                      className={`flex-shrink-0 px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center space-x-2 ${
                          isActive(item.path) 
                              ? 'bg-blue-600/20 text-blue-400' 
                              : 'text-gray-400 hover:text-white hover:bg-gray-800'
                      }`}
                  >
                      <item.icon className="w-4 h-4" />
                      <span>{item.label}</span>
                  </Link>
              ))}
          </div>
      </div>
    </header>
  );
}

export default Header;