import React, { useState } from 'react';
import { Upload, Play, Pause, SkipForward, SkipBack, Volume2, VolumeX, Maximize, Settings, Grid, List, MoreVertical, FileVideo, Clock, HardDrive, CheckCircle } from 'lucide-react';

export function VideoPage() {
  const [videos] = useState([
    { id: 1, name: 'adventure.mp4', duration: '2:15:30', size: '1.2 GB', scenes: 156, status: 'processed', uploaded: '2024-01-10' },
    { id: 2, name: 'nature_doc.mp4', duration: '0:45:12', size: '450 MB', scenes: 67, status: 'processed', uploaded: '2024-01-09' },
    { id: 3, name: 'drama_series_s01.mp4', duration: '4:32:15', size: '2.8 GB', scenes: 312, status: 'processed', uploaded: '2024-01-08' },
    { id: 4, name: 'action_movie.mp4', duration: '1:58:45', size: '1.5 GB', scenes: 189, status: 'processing', uploaded: '2024-01-07' },
    { id: 5, name: 'romance_film.mp4', duration: '2:10:20', size: '1.1 GB', scenes: 98, status: 'processed', uploaded: '2024-01-06' }
  ]);
  
  const [viewMode, setViewMode] = useState('grid');
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold">Video Library</h1>
          <div className="flex items-center gap-4">
            <button className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-lg transition-colors">
              <Upload className="w-5 h-5" />
              Upload Video
            </button>
            <div className="flex items-center bg-gray-800 rounded-lg p-1">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-2 rounded ${viewMode === 'grid' ? 'bg-gray-700' : 'hover:bg-gray-700'}`}
              >
                <Grid className="w-5 h-5" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-2 rounded ${viewMode === 'list' ? 'bg-gray-700' : 'hover:bg-gray-700'}`}
              >
                <List className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
        
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-600/20 rounded-lg flex items-center justify-center">
                <FileVideo className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <p className="text-2xl font-bold">{videos.length}</p>
                <p className="text-sm text-gray-400">Total Videos</p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-green-600/20 rounded-lg flex items-center justify-center">
                <Clock className="w-5 h-5 text-green-400" />
              </div>
              <div>
                <p className="text-2xl font-bold">12:01:22</p>
                <p className="text-sm text-gray-400">Total Duration</p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-purple-600/20 rounded-lg flex items-center justify-center">
                <HardDrive className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <p className="text-2xl font-bold">7.05 GB</p>
                <p className="text-sm text-gray-400">Storage Used</p>
              </div>
            </div>
          </div>
          <div className="bg-gray-800 rounded-xl p-4 border border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-yellow-600/20 rounded-lg flex items-center justify-center">
                <CheckCircle className="w-5 h-5 text-yellow-400" />
              </div>
              <div>
                <p className="text-2xl font-bold">822</p>
                <p className="text-sm text-gray-400">Scenes Detected</p>
              </div>
            </div>
          </div>
        </div>
        
        {/* Video Grid */}
        <div className={viewMode === 'grid' ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4' : 'space-y-4'}>
          {videos.map((video) => (
            <div key={video.id} className="bg-gray-800 rounded-xl overflow-hidden border border-gray-700 hover:border-gray-600 transition-all cursor-pointer group">
              <div className="aspect-video bg-gray-700 relative">
                <div className="absolute inset-0 flex items-center justify-center">
                  <Play className="w-12 h-12 text-gray-400 group-hover:text-white transition-colors" />
                </div>
                {video.status === 'processing' && (
                  <div className="absolute top-2 right-2 bg-yellow-600 text-xs px-2 py-1 rounded">Processing...</div>
                )}
                {video.status === 'processed' && (
                  <div className="absolute top-2 right-2 bg-green-600 text-xs px-2 py-1 rounded">Processed</div>
                )}
              </div>
              <div className="p-4">
                <h3 className="font-semibold text-white mb-1 truncate">{video.name}</h3>
                <div className="flex items-center gap-4 text-sm text-gray-400">
                  <span className="flex items-center gap-1"><Clock className="w-4 h-4" /> {video.duration}</span>
                  <span className="flex items-center gap-1"><HardDrive className="w-4 h-4" /> {video.size}</span>
                </div>
                <p className="text-sm text-blue-400 mt-2">{video.scenes} scenes detected</p>
              </div>
            </div>
          ))}
        </div>
        
        {/* Video Player Modal */}
        {selectedVideo && (
          <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-50" onClick={() => setSelectedVideo(null)}>
            <div className="bg-gray-800 rounded-xl w-full max-w-4xl mx-4" onClick={(e) => e.stopPropagation()}>
              <div className="aspect-video bg-black rounded-t-xl flex items-center justify-center relative">
                <p className="text-gray-400">Video Player - {selectedVideo.name}</p>
                <div className="absolute bottom-4 left-4 right-4 flex items-center gap-4">
                  <button onClick={() => setIsPlaying(!isPlaying)} className="p-2 bg-gray-700 rounded-full hover:bg-gray-600">
                    {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
                  </button>
                  <div className="flex-1 h-1 bg-gray-600 rounded-full">
                    <div className="w-1/3 h-full bg-blue-500 rounded-full" />
                  </div>
                  <span className="text-sm text-gray-400">00:45 / {selectedVideo.duration}</span>
                </div>
              </div>
              <div className="p-4 flex items-center justify-between">
                <h3 className="font-semibold">{selectedVideo.name}</h3>
                <button onClick={() => setSelectedVideo(null)} className="p-2 hover:bg-gray-700 rounded-lg">
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default VideoPage;