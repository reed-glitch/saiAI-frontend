import React, { useState, useEffect, useCallback } from 'react';
import { Upload, FileVideo, X, CheckCircle, Clock, HardDrive, Settings, Loader, RefreshCw, AlertCircle, Play, Image } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import ApiService from '../services/ApiService';
import toast from 'react-hot-toast';
import { useNavigate } from 'react-router-dom';

const apiService = new ApiService();

export function UploadPage() {
  const [files, setFiles] = useState([]);
  const [uploadProgress, setUploadProgress] = useState({});
  const [processing, setProcessing] = useState({});
  const [backendStatus, setBackendStatus] = useState('unknown');
  const [uploadedVideos, setUploadedVideos] = useState([]);
  const [selectedVideo, setSelectedVideo] = useState(null);

  useEffect(() => {
    checkBackend();
    loadUploadedVideos();
  }, []);

  const checkBackend = async () => {
    try {
      await apiService.getHealth();
      setBackendStatus('connected');
    } catch {
      setBackendStatus('disconnected');
    }
  };

  const loadUploadedVideos = async () => {
    setUploadedVideos([
      {
        id: 'dc5ebb3c',
        title: 'scene_test_video.mp4',
        duration: '00:15',
        resolution: '640x360',
        scenes_count: 3,
        status: 'ready',
        thumbnail: '/uploads/scenes/dc5ebb3c/scene_0002.jpg'
      },
      {
        id: '5735bbf3',
        title: 'test_video.mp4',
        duration: '00:05',
        resolution: '640x360',
        scenes_count: 1,
        status: 'ready',
        thumbnail: '/uploads/scenes/5735bbf3/scene_0001.jpg'
      }
    ]);
  };

  const onDrop = useCallback(async (acceptedFiles) => {
    if (backendStatus !== 'connected') {
      toast.error('Backend not connected. Please ensure the server is running.');
      return;
    }

    const newFiles = acceptedFiles.map(file => ({
      file,
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      size: (file.size / (1024 * 1024)).toFixed(2) + ' MB',
      status: 'pending',
      progress: 0
    }));
    setFiles(prev => [...prev, ...newFiles]);
  }, [backendStatus]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/mp4': ['.mp4'],
      'video/mpeg': ['.mpeg', '.mpg'],
      'video/quicktime': ['.mov'],
      'video/x-msvideo': ['.avi'],
      'video/webm': ['.webm'],
      'video/x-matroska': ['.mkv']
    },
    maxSize: 5 * 1024 * 1024 * 1024
  });

  const removeFile = (id) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const uploadFile = async (id) => {
    const fileObj = files.find(f => f.id === id);
    if (!fileObj) return;

    setUploadProgress(prev => ({ ...prev, [id]: 0 }));
    setProcessing(prev => ({ ...prev, [id]: true }));

    try {
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          const current = prev[id] || 0;
          if (current >= 90) {
            clearInterval(progressInterval);
            return prev;
          }
          return { ...prev, [id]: Math.min(current + 10, 85) };
        });
      }, 200);

      const response = await uploadVideoToBackend(fileObj.file);
      
      clearInterval(progressInterval);
      setUploadProgress(prev => ({ ...prev, [id]: 100 }));
      
      setTimeout(() => {
        setProcessing(prev => ({ ...prev, [id]: false }));
        setFiles(prev => prev.map(f => 
          f.id === id ? { ...f, status: 'processed', videoId: response.id } : f
        ));
        
        const newVideo = {
          id: response.id,
          title: response.title,
          duration: response.metadata?.duration_formatted || '00:00',
          resolution: response.metadata?.resolution || 'Unknown',
          scenes_count: response.scenes_count,
          status: response.status,
          thumbnail: response.scenes?.[0]?.thumbnail_path?.replace('\\', '/') || null
        };
        setUploadedVideos(prev => [newVideo, ...prev]);
        
        toast.success(`Video "${fileObj.name}" uploaded and ${response.scenes_count} scenes detected!`);
      }, 1000);

    } catch (error) {
      console.error('Upload error:', error);
      setProcessing(prev => ({ ...prev, [id]: false }));
      toast.error(`Failed to upload "${fileObj.name}": ${error.message}`);
    }
  };

  const uploadVideoToBackend = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/v1/videos/upload`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
  };

  const uploadAll = () => {
    files.filter(f => f.status === 'pending').forEach(f => uploadFile(f.id));
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold">Upload Videos</h1>
          <div className="flex items-center gap-2">
            {backendStatus === 'connected' ? (
              <span className="flex items-center gap-2 text-green-400">
                <CheckCircle className="w-4 h-4" />
                Backend Connected
              </span>
            ) : (
              <span className="flex items-center gap-2 text-red-400">
                <AlertCircle className="w-4 h-4" />
                Backend Disconnected
              </span>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div>
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all mb-6 ${
                isDragActive 
                  ? 'border-blue-500 bg-blue-500/10' 
                  : 'border-gray-700 hover:border-blue-500 hover:bg-gray-800'
              }`}
            >
              <input {...getInputProps()} />
              <div className="w-16 h-16 mx-auto bg-gradient-to-br from-blue-600/20 to-purple-600/20 rounded-2xl flex items-center justify-center mb-4">
                <Upload className="w-8 h-8 text-blue-400" />
              </div>
              <p className="text-xl text-gray-300 mb-2">
                {isDragActive ? 'Drop videos here' : 'Drag & drop videos'}
              </p>
              <p className="text-gray-500">or click to browse</p>
              <p className="text-gray-600 text-sm mt-4">MP4, MOV, AVI, MKV, WebM • Max 5GB</p>
            </div>

            {files.length > 0 && (
              <div className="bg-gray-800 rounded-xl border border-gray-700 mb-6">
                <div className="p-4 border-b border-gray-700 flex items-center justify-between">
                  <h2 className="font-semibold">Queue ({files.length})</h2>
                  <button
                    onClick={uploadAll}
                    className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-lg text-white flex items-center gap-2"
                  >
                    <Upload className="w-4 h-4" />
                    Upload All
                  </button>
                </div>
                <div className="divide-y divide-gray-700 max-h-64 overflow-y-auto">
                  {files.map((file) => (
                    <div key={file.id} className="p-4">
                      <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-gray-700 rounded-lg flex items-center justify-center flex-shrink-0">
                          <FileVideo className="w-6 h-6 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="font-medium text-white truncate">{file.name}</p>
                          <p className="text-sm text-gray-400">{file.size}</p>
                          {uploadProgress[file.id] !== undefined && uploadProgress[file.id] > 0 && (
                            <div className="mt-2 h-1 bg-gray-700 rounded-full overflow-hidden">
                              <div 
                                className="h-full bg-gradient-to-r from-blue-600 to-purple-600 transition-all duration-300"
                                style={{ width: `${uploadProgress[file.id]}%` }}
                              />
                            </div>
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          {file.status === 'pending' && (
                            <button
                              onClick={() => uploadFile(file.id)}
                              className="p-2 bg-blue-600 hover:bg-blue-700 rounded-lg"
                            >
                              <Upload className="w-4 h-4" />
                            </button>
                          )}
                          {file.status === 'processed' && (
                            <span className="flex items-center gap-1 text-green-400">
                              <CheckCircle className="w-5 h-5" />
                            </span>
                          )}
                          {processing[file.id] && (
                            <span className="flex items-center gap-1 text-yellow-400">
                              <Loader className="w-5 h-5 animate-spin" />
                            </span>
                          )}
                          <button
                            onClick={() => removeFile(file.id)}
                            className="p-2 hover:bg-gray-700 rounded-lg"
                          >
                            <X className="w-5 h-5 text-gray-400" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
              <h2 className="font-semibold mb-4 flex items-center gap-2">
                <Settings className="w-5 h-5 text-gray-400" />
                Processing Settings
              </h2>
              <div className="space-y-3">
                <div className="flex items-center gap-3 p-3 bg-gray-700/50 rounded-lg">
                  <CheckCircle className="w-5 h-5 text-green-400" />
                  <div>
                    <p className="font-medium text-white">Auto-detect scenes</p>
                    <p className="text-sm text-gray-400">AI extracts key scenes from video</p>
                  </div>
                </div>
                <div className="flex items-center gap-3 p-3 bg-gray-700/50 rounded-lg">
                  <CheckCircle className="w-5 h-5 text-green-400" />
                  <div>
                    <p className="font-medium text-white">Generate thumbnails</p>
                    <p className="text-sm text-gray-400">Create preview thumbnails for scenes</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div>
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
              <Image className="w-5 h-5 text-blue-400" />
              Your Videos
            </h2>
            
            {uploadedVideos.length > 0 ? (
              <div className="space-y-4">
                {uploadedVideos.map((video) => (
                  <div 
                    key={video.id}
                    className="bg-gray-800 rounded-xl overflow-hidden border border-gray-700 hover:border-blue-500/50 transition-all cursor-pointer"
                    onClick={() => setSelectedVideo(video)}
                  >
                    <div className="flex">
                      <div className="w-40 h-28 bg-gray-700 flex-shrink-0 relative overflow-hidden">
                        {video.thumbnail ? (
                          <img 
                            src={`http://localhost:8000/${video.thumbnail}`} 
                            alt={video.title}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            <FileVideo className="w-10 h-10 text-gray-500" />
                          </div>
                        )}
                        <div className="absolute bottom-2 right-2 bg-black/70 px-2 py-1 rounded text-xs">
                          {video.duration}
                        </div>
                        <div className="absolute inset-0 flex items-center justify-center bg-black/50 opacity-0 hover:opacity-100 transition-opacity">
                          <Play className="w-8 h-8 text-white" />
                        </div>
                      </div>
                      <div className="p-4 flex-1">
                        <h3 className="font-semibold text-white mb-1 truncate">{video.title}</h3>
                        <div className="flex items-center gap-4 text-sm text-gray-400 mb-2">
                          <span className="flex items-center gap-1">
                            <Image className="w-3 h-3" />
                            {video.resolution}
                          </span>
                          <span className="flex items-center gap-1">
                            <FileVideo className="w-3 h-3" />
                            {video.scenes_count} scenes
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className={`px-2 py-1 rounded text-xs ${
                            video.status === 'ready' 
                              ? 'bg-green-600/30 text-green-400' 
                              : 'bg-yellow-600/30 text-yellow-400'
                          }`}>
                            {video.status === 'ready' ? 'Ready' : 'Processing'}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="bg-gray-800 rounded-xl p-8 text-center border border-gray-700">
                <FileVideo className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                <p className="text-gray-400">No videos uploaded yet</p>
                <p className="text-gray-600 text-sm mt-2">Upload videos to start detecting scenes</p>
              </div>
            )}

            {selectedVideo && (
              <div className="mt-6 bg-gray-800 rounded-xl p-6 border border-gray-700">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="font-semibold">{selectedVideo.title}</h3>
                  <button 
                    onClick={() => setSelectedVideo(null)}
                    className="p-1 hover:bg-gray-700 rounded"
                  >
                    <X className="w-5 h-5 text-gray-400" />
                  </button>
                </div>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div className="p-3 bg-gray-700/50 rounded">
                    <p className="text-gray-400">Duration</p>
                    <p className="font-medium">{selectedVideo.duration}</p>
                  </div>
                  <div className="p-3 bg-gray-700/50 rounded">
                    <p className="text-gray-400">Resolution</p>
                    <p className="font-medium">{selectedVideo.resolution}</p>
                  </div>
                  <div className="p-3 bg-gray-700/50 rounded">
                    <p className="text-gray-400">Scenes</p>
                    <p className="font-medium">{selectedVideo.scenes_count}</p>
                  </div>
                  <div className="p-3 bg-gray-700/50 rounded">
                    <p className="text-gray-400">Status</p>
                    <p className="font-medium capitalize">{selectedVideo.status}</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default UploadPage;
