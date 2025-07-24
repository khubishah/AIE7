import React, { useState, useRef, useEffect } from 'react';
import { v4 as uuidv4 } from 'uuid';
import './App.css';

// Types
interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, any>;
  result?: any;
  timestamp: Date;
  status: 'pending' | 'completed' | 'error';
}

interface EmailStatus {
  sent: boolean;
  recipient?: string;
  messageId?: string;
  subject?: string;
  error?: string;
}

interface AnalysisResult {
  content: string;
  stockSymbol?: string;
  financialMetrics?: Record<string, any>;
  recommendation?: 'BUY' | 'SELL' | 'HOLD';
  confidence?: number;
}

interface AnalysisState {
  isAnalyzing: boolean;
  query: string;
  userEmail: string;
  currentNode: string;
  toolCalls: ToolCall[];
  result: AnalysisResult | null;
  emailStatus: EmailStatus | null;
  progress: number;
  error: string | null;
}

const App: React.FC = () => {
  const [analysisState, setAnalysisState] = useState<AnalysisState>({
    isAnalyzing: false,
    query: '',
    userEmail: 'shah.khubi@gmail.com',
    currentNode: '',
    toolCalls: [],
    result: null,
    emailStatus: null,
    progress: 0,
    error: null
  });

  const [isConnected, setIsConnected] = useState(false);
  const socketRef = useRef<WebSocket | null>(null);
  const sessionIdRef = useRef<string>(uuidv4());

  // Initialize WebSocket connection
  useEffect(() => {
    const wsUrl = `ws://${window.location.hostname}:8000/ws/${sessionIdRef.current}`;
    console.log('Connecting to WebSocket:', wsUrl);
    
    const socket = new WebSocket(wsUrl);
    socketRef.current = socket;

    socket.onopen = () => {
      console.log('Connected to backend');
      setIsConnected(true);
    };

    socket.onclose = () => {
      console.log('Disconnected from backend');
      setIsConnected(false);
    };

    socket.onerror = (error) => {
      console.error('WebSocket error:', error);
      setIsConnected(false);
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('Received message:', data);

        if (data.type === 'agent_update') {
          setAnalysisState(prev => ({
            ...prev,
            currentNode: data.node || prev.currentNode,
            toolCalls: data.toolCall ? [...prev.toolCalls, data.toolCall] : prev.toolCalls,
            progress: data.progress || prev.progress,
            error: data.error || prev.error,
          }));
        } else if (data.type === 'analysis_complete') {
          setAnalysisState(prev => ({
            ...prev,
            result: data.result,
            emailStatus: data.emailStatus,
            isAnalyzing: false,
            progress: 100
          }));
        } else if (data.type === 'analysis_error') {
          setAnalysisState(prev => ({
            ...prev,
            error: data.error,
            isAnalyzing: false
          }));
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    // Cleanup on unmount
    return () => {
      if (socket.readyState === WebSocket.OPEN) {
        socket.close();
      }
    };
  }, []);

  const handleStartAnalysis = async (query: string, email: string) => {
    if (!socketRef.current || !isConnected) {
      alert('Not connected to server. Please wait a moment and try again.');
      return;
    }

    setAnalysisState({
      isAnalyzing: true,
      query,
      userEmail: email,
      currentNode: 'Starting analysis...',
      toolCalls: [],
      result: null,
      emailStatus: null,
      progress: 10,
      error: null
    });

    // Send WebSocket message to start analysis
    socketRef.current.send(JSON.stringify({
      type: 'start_analysis',
      query,
      userEmail: email
    }));
  };

  const handleReset = () => {
    setAnalysisState({
      isAnalyzing: false,
      query: '',
      userEmail: 'shah.khubi@gmail.com',
      currentNode: '',
      toolCalls: [],
      result: null,
      emailStatus: null,
      progress: 0,
      error: null
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-700/50 bg-slate-900/80 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg">
                <div className="h-8 w-8 text-white flex items-center justify-center">📈</div>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">Investment Research Assistant</h1>
                <p className="text-slate-400">AI-Powered Financial Analysis with LangGraph</p>
              </div>
            </div>
            
                         <div className="flex items-center space-x-4">
               <div className={`flex items-center space-x-2 px-3 py-1 rounded-full ${
                 isConnected ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'
               }`}>
                 <div className={`w-2 h-2 rounded-full ${
                   isConnected ? 'bg-green-400' : 'bg-red-400'
                 }`} />
                 <span className="text-sm font-medium">
                   {isConnected ? 'Connected' : 'Connecting...'}
                 </span>
               </div>
             </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Query Form */}
          <div className="lg:col-span-1">
            <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
              <h2 className="text-xl font-semibold text-white mb-6 flex items-center">
                <span className="mr-2">📨</span>
                Investment Query
              </h2>
              
              {/* Simple Query Form */}
              <form onSubmit={(e) => {
                e.preventDefault();
                const formData = new FormData(e.target as HTMLFormElement);
                const query = formData.get('query') as string;
                const email = formData.get('email') as string;
                handleStartAnalysis(query, email);
              }} className="space-y-4">
                <div>
                  <label htmlFor="query" className="block text-sm font-medium text-slate-300 mb-2">
                    Investment Query
                  </label>
                  <textarea
                    id="query"
                    name="query"
                    placeholder="Enter your investment question or stock ticker..."
                    className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                    rows={4}
                    required
                  />
                </div>

                <div>
                  <label htmlFor="email" className="block text-sm font-medium text-slate-300 mb-2">
                    Email for Report Delivery
                  </label>
                  <input
                    id="email"
                    name="email"
                    type="email"
                    defaultValue={analysisState.userEmail}
                    placeholder="your.email@example.com"
                    className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>

                <button
                  type="submit"
                  disabled={analysisState.isAnalyzing}
                  className={`w-full flex items-center justify-center space-x-2 py-3 px-6 rounded-lg font-medium transition-all ${
                    !analysisState.isAnalyzing
                      ? 'bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white shadow-lg hover:shadow-xl'
                      : 'bg-slate-700 text-slate-400 cursor-not-allowed'
                  }`}
                >
                  {analysisState.isAnalyzing ? (
                    <>
                      <div className="w-4 h-4 border-2 border-slate-400 border-t-transparent rounded-full animate-spin" />
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <span>📤</span>
                      <span>Start Analysis</span>
                    </>
                  )}
                </button>
              </form>

              {analysisState.isAnalyzing && (
                <div className="mt-6 p-4 bg-blue-900/30 border border-blue-500/30 rounded-lg">
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
                    <span className="text-blue-200 text-sm font-medium">Analysis in progress...</span>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Right Column - Status & Results */}
          <div className="lg:col-span-2 space-y-6">
            {!analysisState.isAnalyzing && !analysisState.result && (
              <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-8 text-center">
                <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full mx-auto mb-4 flex items-center justify-center">
                  <span className="text-2xl">📈</span>
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">
                  Ready for Investment Analysis
                </h3>
                <p className="text-slate-400 mb-6">
                  Enter a stock ticker or investment question to get started with AI-powered financial research.
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
                  <div className="p-4 bg-slate-700/30 rounded-lg">
                    <h4 className="font-medium text-white mb-2">Example Queries:</h4>
                    <ul className="text-sm text-slate-300 space-y-1">
                      <li>• "Analyze Tesla (TSLA) stock"</li>
                      <li>• "Should I invest in Apple?"</li>
                      <li>• "Microsoft financial outlook"</li>
                    </ul>
                  </div>
                  <div className="p-4 bg-slate-700/30 rounded-lg">
                    <h4 className="font-medium text-white mb-2">Features:</h4>
                    <ul className="text-sm text-slate-300 space-y-1">
                      <li>• Real-time market data</li>
                      <li>• Financial ratio analysis</li>
                      <li>• Email report delivery</li>
                    </ul>
                  </div>
                </div>
              </div>
            )}

                         {analysisState.isAnalyzing && (
               <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
                 <h2 className="text-xl font-semibold text-white mb-6 flex items-center">
                   <span className="mr-2">⚡</span>
                   Analysis Progress
                 </h2>
                 
                 <div className="mb-6">
                   <div className="flex items-center justify-between mb-2">
                     <span className="text-sm font-medium text-slate-300">Overall Progress</span>
                     <span className="text-sm text-slate-400">{analysisState.progress}%</span>
                   </div>
                   <div className="w-full bg-slate-700/50 rounded-full h-2">
                     <div
                       className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full transition-all duration-500"
                       style={{ width: `${analysisState.progress}%` }}
                     />
                   </div>
                 </div>

                 <div className="p-4 bg-blue-900/20 border border-blue-500/20 rounded-lg">
                   <div className="flex items-center space-x-3">
                     <div className="p-2 bg-blue-500/20 rounded-lg">
                       <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
                     </div>
                     <div>
                       <h3 className="font-medium text-white">{analysisState.currentNode || 'Processing...'}</h3>
                       <p className="text-sm text-blue-200">Currently processing...</p>
                     </div>
                   </div>
                 </div>

                 {analysisState.error && (
                   <div className="mt-4 p-4 bg-red-900/30 border border-red-500/30 rounded-lg">
                     <div className="flex items-center space-x-2">
                       <span className="text-red-400">❌</span>
                       <span className="text-red-200 font-medium">Analysis Error</span>
                     </div>
                     <p className="text-red-200 text-sm mt-1">{analysisState.error}</p>
                   </div>
                 )}

                 <div className="mt-6">
                   <button
                     onClick={handleReset}
                     className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors"
                   >
                     Cancel Analysis
                   </button>
                 </div>
               </div>
             )}

             {analysisState.result && !analysisState.isAnalyzing && (
               <div className="space-y-6">
                 {/* Results Header */}
                 <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
                   <div className="flex items-center justify-between">
                     <div className="flex items-center space-x-3">
                       <div className="p-2 bg-green-500/20 rounded-lg">
                         <span className="text-green-400">✅</span>
                       </div>
                       <div>
                         <h2 className="text-xl font-semibold text-white">Analysis Complete</h2>
                         <p className="text-slate-400">Investment research for: {analysisState.query}</p>
                       </div>
                     </div>
                     <button
                       onClick={handleReset}
                       className="flex items-center space-x-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors"
                     >
                       <span>🔄</span>
                       <span>New Analysis</span>
                     </button>
                   </div>
                 </div>

                 {/* Email Status */}
                 {analysisState.emailStatus && (
                   <div className={`p-4 rounded-xl border ${
                     analysisState.emailStatus.sent 
                       ? 'bg-green-900/20 border-green-500/30' 
                       : 'bg-red-900/20 border-red-500/30'
                   }`}>
                     <div className="flex items-center space-x-3">
                       <div className={`p-2 rounded-lg ${
                         analysisState.emailStatus.sent ? 'bg-green-500/20' : 'bg-red-500/20'
                       }`}>
                         <span className={analysisState.emailStatus.sent ? 'text-green-400' : 'text-red-400'}>
                           {analysisState.emailStatus.sent ? '📧' : '❌'}
                         </span>
                       </div>
                       <div className="flex-1">
                         <h3 className={`font-medium ${
                           analysisState.emailStatus.sent ? 'text-green-200' : 'text-red-200'
                         }`}>
                           {analysisState.emailStatus.sent ? 'Report Sent Successfully' : 'Email Delivery Failed'}
                         </h3>
                         <p className="text-sm text-slate-400">
                           {analysisState.emailStatus.sent 
                             ? `Delivered to ${analysisState.emailStatus.recipient}`
                             : analysisState.emailStatus.error || 'Unknown error occurred'
                           }
                         </p>
                       </div>
                     </div>
                   </div>
                 )}

                 {/* Investment Recommendation */}
                 {analysisState.result.recommendation && (
                   <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
                     <h3 className="text-lg font-semibold text-white mb-4">Investment Recommendation</h3>
                     <div className="flex items-center space-x-4">
                       <div className="flex items-center space-x-2">
                         <span className={`text-2xl ${
                           analysisState.result.recommendation === 'BUY' ? 'text-green-400' :
                           analysisState.result.recommendation === 'SELL' ? 'text-red-400' : 'text-yellow-400'
                         }`}>
                           {analysisState.result.recommendation === 'BUY' ? '📈' :
                            analysisState.result.recommendation === 'SELL' ? '📉' : '⏸️'}
                         </span>
                         <span className={`text-xl font-bold ${
                           analysisState.result.recommendation === 'BUY' ? 'text-green-400' :
                           analysisState.result.recommendation === 'SELL' ? 'text-red-400' : 'text-yellow-400'
                         }`}>
                           {analysisState.result.recommendation}
                         </span>
                       </div>
                       {analysisState.result.stockSymbol && (
                         <span className="px-3 py-1 bg-blue-500/20 text-blue-300 rounded-full text-sm font-medium">
                           {analysisState.result.stockSymbol}
                         </span>
                       )}
                     </div>
                   </div>
                 )}

                 {/* Analysis Content */}
                 <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
                   <div className="flex items-center justify-between mb-4">
                     <h3 className="text-lg font-semibold text-white">Detailed Analysis</h3>
                     <button
                       onClick={() => navigator.clipboard.writeText(analysisState.result?.content || '')}
                       className="flex items-center space-x-2 px-3 py-1 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors text-sm"
                     >
                       <span>📋</span>
                       <span>Copy</span>
                     </button>
                   </div>
                   
                   <div className="bg-slate-900/50 rounded-lg p-4 max-h-96 overflow-y-auto">
                     <div className="text-slate-300 whitespace-pre-wrap text-sm leading-relaxed">
                       {analysisState.result.content}
                     </div>
                   </div>
                 </div>
               </div>
             )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default App; 