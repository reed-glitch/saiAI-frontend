import React, { useState, useEffect } from 'react';
import { Search, Calendar, Clock, FileVideo, Eye, Download, X, Play, Image } from 'lucide-react';
import toast from 'react-hot-toast';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export function SearchPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [allScenes, setAllScenes] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [loading, setLoading] = useState(true);
  const [totalVideos, setTotalVideos] = useState(0);
  const [totalScenes, setTotalScenes] = useState(0);

  useEffect(() => {
    loadAllContent();
  }, []);

  const loadAllContent = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/v1/library/all`);
      if (response.ok) {
        const data = await response.json();
        setAllScenes(data.scenes || []);
        setTotalVideos(data.total_videos || 0);
        setTotalScenes(data.total_scenes || 0);
      }
    } catch (error) {
      console.error('Failed to load content:', error);
      toast.error('Failed to load video library');
    }
    setLoading(false);
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    setIsSearching(true);
    try {
      const response = await fetch(`${API_URL}/api/v1/library/search?q=${encodeURIComponent(searchQuery)}`);
      if (response.ok) {
        const data = await response.json();
        setSearchResults(data.results || []);
      } else {
        toast.error('Search failed');
      }
    } catch (error) {
      console.error('Search error:', error);
      toast.error('Search failed');
    }
    setIsSearching(false);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const clearSearch = () => {
    setSearchQuery('');
    setSearchResults([]);
  };

  const displayResults = searchQuery.trim() ? searchResults : allScenes;

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold">Search Library</h1>
          <div className="flex items-center gap-4 text-sm text-gray-400">
            <span className="flex items-center gap-1">
              <FileVideo className="w-4 h-4" />
              {totalVideos} videos
            </span>
            <span className="flex items-center gap-1">
              <Image className="w-4 h-4" />
              {totalScenes} scenes
            </span>
          </div>
        </div>
        
        <div className="bg-gray-800 rounded-xl p-6 mb-8 border border-gray-700">
          <div className="flex gap-4">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Search by video name, scene number, or timestamp..."
                className="w-full bg-gray-700 border border-gray-600 rounded-lg pl-12 pr-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              />
              {searchQuery && (
                <button onClick={clearSearch} className="absolute right-4 top-1/2 transform -translate-y-1/2">
                  <X className="w-5 h-5 text-gray-400 hover:text-white" />
                </button>
              )}
            </div>
            <button
              onClick={handleSearch}
              disabled={isSearching}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-600/50 px-8 py-3 rounded-lg font-medium transition-colors"
            >
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>
        
        {loading ? (
          <div className="text-center py-16">
            <div className="w-8 h-8 border-2 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <p className="text-gray-400">Loading video library...</p>
          </div>
        ) : displayResults.length > 0 ? (
          <div className="space-y-4">
            <p className="text-gray-400 mb-4">
              {searchQuery.trim() 
                ? `Found ${displayResults.length} results for "${searchQuery}"`
                : `Showing all ${displayResults.length} scenes from your library`}
            </p>
            {displayResults.map((result) => (
              <div 
                key={result.id} 
                className="bg-gray-800 rounded-xl p-4 border border-gray-700 hover:border-gray-600 transition-all cursor-pointer group"
              >
                <div className="flex gap-4">
                  <div className="w-48 h-28 bg-gray-700 rounded-lg flex-shrink-0 relative overflow-hidden">
                    {result.thumbnail_path ? (
                      <img 
                        src={`${API_URL}/${result.thumbnail_path}`} 
                        alt={result.video_title || 'Scene'}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <FileVideo className="w-8 h-8 text-gray-500" />
                      </div>
                    )}
                    <div className="absolute inset-0 flex items-center justify-center bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity">
                      <Play className="w-8 h-8 text-white" />
                    </div>
                    <div className="absolute bottom-2 right-2 bg-black/70 px-2 py-1 rounded text-xs">
                      {result.timestamp}
                    </div>
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-white text-lg mb-1 group-hover:text-blue-400 transition-colors">
                      {result.video_title || 'Untitled Video'} - Scene {result.scene_number}
                    </h3>
                    <div className="flex items-center gap-4 text-sm text-gray-400 mb-2">
                      <span className="flex items-center gap-1">
                        <FileVideo className="w-4 h-4" />
                        {result.video_id}
                      </span>
                      <span className="flex items-center gap-1">
                        <Clock className="w-4 h-4" />
                        {result.timestamp}
                      </span>
                    </div>
                    {result.similarity && (
                      <div className="flex items-center gap-2">
                        <div className="flex-1 h-2 bg-gray-700 rounded-full max-w-xs">
                          <div 
                            className="h-full bg-gradient-to-r from-blue-600 to-purple-600 rounded-full"
                            style={{ width: `${result.similarity * 100}%` }}
                          />
                        </div>
                        <span className="text-blue-400 font-medium">
                          {Math.round(result.similarity * 100)}% match
                        </span>
                      </div>
                    )}
                  </div>
                  <div className="flex flex-col gap-2">
                    <button className="p-2 bg-gray-700 hover:bg-blue-600 rounded-lg transition-colors">
                      <Eye className="w-5 h-5 text-gray-300" />
                    </button>
                    <button className="p-2 bg-gray-700 hover:bg-green-600 rounded-lg transition-colors">
                      <Download className="w-5 h-5 text-gray-300" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16">
            <Search className="w-16 h-16 text-gray-600 mx-auto mb-4" />
            {totalScenes === 0 ? (
              <>
                <p className="text-gray-400 text-lg">No videos in your library</p>
                <p className="text-gray-600 text-sm mt-2">Upload videos to enable search</p>
              </>
            ) : (
              <p className="text-gray-400 text-lg">No results found for "{searchQuery}"</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default SearchPage;
