import { useEffect, useRef, useState } from 'react';
import { io, Socket } from 'socket.io-client';
import { WebSocketHookProps, WebSocketMessage, AgentUpdate } from '../types';

export const useWebSocket = ({ onUpdate }: WebSocketHookProps) => {
  const [isConnected, setIsConnected] = useState(false);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    // Connect to the backend WebSocket server
    const socket = io(process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000', {
      transports: ['websocket'],
      upgrade: true,
    });

    socketRef.current = socket;

    socket.on('connect', () => {
      console.log('Connected to backend');
      setIsConnected(true);
    });

    socket.on('disconnect', () => {
      console.log('Disconnected from backend');
      setIsConnected(false);
    });

    socket.on('agent_update', (update: AgentUpdate) => {
      console.log('Received agent update:', update);
      onUpdate(update);
    });

    socket.on('analysis_complete', (data: any) => {
      console.log('Analysis complete:', data);
      onUpdate({
        type: 'complete',
        result: data.result,
        emailStatus: data.emailStatus,
        isComplete: true
      });
    });

    socket.on('analysis_error', (error: string) => {
      console.error('Analysis error:', error);
      onUpdate({
        type: 'error',
        error,
        isComplete: true
      });
    });

    // Cleanup on unmount
    return () => {
      socket.disconnect();
    };
  }, [onUpdate]);

  const sendMessage = (message: WebSocketMessage) => {
    if (socketRef.current && isConnected) {
      console.log('Sending message:', message);
      socketRef.current.emit('start_analysis', message);
    } else {
      console.error('WebSocket not connected');
    }
  };

  return {
    sendMessage,
    isConnected,
  };
}; 