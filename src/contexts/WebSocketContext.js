import React, { createContext, useContext, useState, useEffect } from 'react';
import { io } from 'socket.io-client';

const WebSocketContext = createContext({
  socket: null,
  isConnected: false,
  connectionError: null,
  connect: () => {},
  disconnect: () => {},
});

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [connectionError, setConnectionError] = useState(null);
  
  const connect = (searchId) => {
    setConnectionError(null);
    
    if (socket) {
      socket.disconnect();
    }
    
    try {
      const newSocket = io('ws://localhost:8000/api/v1/advanced/ws/' + searchId, {
        transports: ['websocket'],
        timeout: 5000,
        reconnection: true,
        reconnectionAttempts: 3,
        reconnectionDelay: 1000
      });
      
      newSocket.on('connect', () => {
        setIsConnected(true);
        setConnectionError(null);
        console.log('Connected to saiAI WebSocket');
      });
      
      newSocket.on('disconnect', () => {
        setIsConnected(false);
        console.log('Disconnected from saiAI WebSocket');
      });
      
      newSocket.on('connect_error', (error) => {
        setConnectionError('Unable to connect to saiAI backend. Please ensure the backend is running on port 8000.');
        console.log('WebSocket connection error:', error.message);
      });
      
      newSocket.on('message', (data) => {
        try {
          const message = JSON.parse(data);
          console.log('WebSocket message:', message);
        } catch (e) {
          console.log('WebSocket message:', data);
        }
      });
      
      setSocket(newSocket);
    } catch (error) {
      setConnectionError('Failed to create WebSocket connection');
    }
  };
  
  const disconnect = () => {
    if (socket) {
      socket.disconnect();
      setSocket(null);
      setIsConnected(false);
      setConnectionError(null);
    }
  };
  
  return (
    <WebSocketContext.Provider value={{ socket, isConnected, connectionError, connect, disconnect }}>
      {children}
    </WebSocketContext.Provider>
  );
};

export const useWebSocket = () => useContext(WebSocketContext);
