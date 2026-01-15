import React, { createContext, useContext, useState } from 'react';

const PerformanceContext = createContext({
  recordRequestStart: () => {},
  recordRequestEnd: () => {},
  getMetrics: () => {},
});

export const PerformanceProvider = ({ children }) => {
  const [metrics, setMetrics] = useState({});
  
  const recordRequestStart = (requestId, requestType) => {
    const startTime = Date.now();
    setMetrics(prev => ({
      ...prev,
      [requestId]: {
        type: requestType,
        startTime: startTime,
        status: 'active'
      }
    }));
  };
  
  const recordRequestEnd = (requestId, requestType, success = true, error = null) => {
    const endTime = Date.now();
    
    setMetrics(prev => {
      const request = prev[requestId];
      if (request) {
        const duration = endTime - request.startTime;
        
        return {
          ...prev,
          [requestId]: {
            ...request,
            endTime: endTime,
            duration: duration,
            status: success ? 'completed' : 'failed',
            error: error
          }
        }
      }
      return prev;
    });
  };
  
  const getMetrics = () => {
    return metrics;
  };
  
  return (
    <PerformanceContext.Provider value={{ recordRequestStart, recordRequestEnd, getMetrics }}>
      {children}
    </PerformanceContext.Provider>
  );
};

export const usePerformance = () => useContext(PerformanceContext);
