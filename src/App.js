import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from 'react-query';
import { Toaster } from 'react-hot-toast';
import { ThemeProvider } from './contexts/ThemeContext';
import { WebSocketProvider } from './contexts/WebSocketContext';
import { PerformanceProvider } from './contexts/PerformanceContext';
import { Header } from './components/Header';
import { HomePage } from './pages/HomePage';
import { SearchPage } from './pages/SearchPage';
import { VideoPage } from './pages/VideoPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { DashboardPage } from './pages/DashboardPage';
import { AuthPage } from './pages/AuthPage';
import { UploadPage } from './pages/UploadPage';
import './styles/globals.css';

const queryClient = new QueryClient();

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    window.onerror = function(msg, url, line, col, error) {
      console.log('Global error:', msg);
      return true;
    };
  }, []);

  const PrivateRoute = ({ children }) => {
    return isAuthenticated ? children : <Navigate to="/auth" />;
  };

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <WebSocketProvider>
          <PerformanceProvider>
            <Router>
              <div className="min-h-screen bg-gray-900 text-white">
                <Routes>
                  <Route path="/auth" element={<AuthPage />} />
                  <Route path="/" element={<HomePage />} />
                  <Route path="/search" element={<SearchPage />} />
                  <Route path="/upload" element={<><Header /><UploadPage /></>} />
                  <Route path="/videos" element={<><Header /><VideoPage /></>} />
                  <Route path="/analytics" element={<><Header /><AnalyticsPage /></>} />
                  <Route 
                    path="/dashboard" 
                    element={
                      <PrivateRoute>
                        <DashboardPage />
                      </PrivateRoute>
                    } 
                  />
                </Routes>
                <Toaster
                  position="top-right"
                  toastOptions={{
                    style: {
                        background: '#1F2937',
                        color: '#F3F4F6',
                        border: '1px solid #374151'
                      }
                  }}
                />
              </div>
            </Router>
          </PerformanceProvider>
        </WebSocketProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

export default App;