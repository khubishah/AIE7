import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Activity, 
  CheckCircle, 
  Clock, 
  AlertCircle, 
  TrendingUp, 
  Database, 
  Search, 
  Mail,
  ArrowRight,
  Loader2
} from 'lucide-react';
import { ToolCall } from '../types';

interface AnalysisProgressProps {
  currentNode: string;
  toolCalls: ToolCall[];
  progress: number;
  error: string | null;
}

const getToolIcon = (toolName: string) => {
  const name = toolName.toLowerCase();
  if (name.includes('financial') || name.includes('ratio')) return Database;
  if (name.includes('stock') || name.includes('yahoo')) return TrendingUp;
  if (name.includes('search') || name.includes('tavily')) return Search;
  if (name.includes('email') || name.includes('gmail')) return Mail;
  return Activity;
};

const getNodeDisplayName = (nodeName: string): string => {
  const nodeMap: Record<string, string> = {
    'investment_agent': 'Analyzing Investment Query',
    'execute_tools': 'Gathering Financial Data',
    'continue_research': 'Conducting Additional Research',
    'send_final_email': 'Preparing Email Report',
    'Starting analysis...': 'Initializing Analysis'
  };
  
  return nodeMap[nodeName] || nodeName;
};

const AnalysisProgress: React.FC<AnalysisProgressProps> = ({
  currentNode,
  toolCalls,
  progress,
  error
}) => {
  const completedTools = toolCalls.filter(tool => tool.status === 'completed').length;
  const totalTools = toolCalls.length;

  return (
    <div className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-white flex items-center">
          <Activity className="h-5 w-5 mr-2 text-blue-400" />
          Analysis Progress
        </h2>
        <div className="text-sm text-slate-400">
          {completedTools}/{totalTools} tools completed
        </div>
      </div>

      {error && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-6 p-4 bg-red-900/30 border border-red-500/30 rounded-lg"
        >
          <div className="flex items-center space-x-2">
            <AlertCircle className="h-4 w-4 text-red-400" />
            <span className="text-red-200 font-medium">Analysis Error</span>
          </div>
          <p className="text-red-200 text-sm mt-1">{error}</p>
        </motion.div>
      )}

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-slate-300">Overall Progress</span>
          <span className="text-sm text-slate-400">{Math.round(progress)}%</span>
        </div>
        <div className="w-full bg-slate-700/50 rounded-full h-2">
          <motion.div
            className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>

      {/* Current Node Status */}
      <motion.div
        key={currentNode}
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        className="mb-6 p-4 bg-blue-900/20 border border-blue-500/20 rounded-lg"
      >
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-500/20 rounded-lg">
            <Loader2 className="h-4 w-4 text-blue-400 animate-spin" />
          </div>
          <div>
            <h3 className="font-medium text-white">{getNodeDisplayName(currentNode)}</h3>
            <p className="text-sm text-blue-200">Currently processing...</p>
          </div>
        </div>
      </motion.div>

      {/* Tool Calls Timeline */}
      <div>
        <h3 className="text-lg font-medium text-white mb-4 flex items-center">
          <ArrowRight className="h-4 w-4 mr-2 text-purple-400" />
          Tool Execution Timeline
        </h3>
        
        {toolCalls.length === 0 ? (
          <div className="text-center py-8 text-slate-400">
            <Clock className="h-8 w-8 mx-auto mb-2 opacity-50" />
            <p>Waiting for tool calls...</p>
          </div>
        ) : (
          <div className="space-y-3 max-h-64 overflow-y-auto">
            <AnimatePresence>
              {toolCalls.map((tool, index) => {
                const ToolIcon = getToolIcon(tool.name);
                
                return (
                  <motion.div
                    key={tool.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`p-4 rounded-lg border ${
                      tool.status === 'completed' 
                        ? 'bg-green-900/20 border-green-500/20' 
                        : tool.status === 'error'
                        ? 'bg-red-900/20 border-red-500/20'
                        : 'bg-slate-700/30 border-slate-600/30'
                    }`}
                  >
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-lg ${
                        tool.status === 'completed' 
                          ? 'bg-green-500/20' 
                          : tool.status === 'error'
                          ? 'bg-red-500/20'
                          : 'bg-slate-600/50'
                      }`}>
                        {tool.status === 'completed' ? (
                          <CheckCircle className="h-4 w-4 text-green-400" />
                        ) : tool.status === 'error' ? (
                          <AlertCircle className="h-4 w-4 text-red-400" />
                        ) : (
                          <ToolIcon className="h-4 w-4 text-slate-400" />
                        )}
                      </div>
                      
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <h4 className="font-medium text-white truncate">
                            {tool.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          </h4>
                          <span className="text-xs text-slate-400">
                            {tool.timestamp.toLocaleTimeString()}
                          </span>
                        </div>
                        
                        <div className="mt-1">
                          <p className="text-sm text-slate-300">
                            {tool.arguments && Object.keys(tool.arguments).length > 0 && (
                              <span>
                                {Object.entries(tool.arguments).map(([key, value]) => (
                                  <span key={key} className="inline-block mr-2">
                                    <span className="text-slate-400">{key}:</span> 
                                    <span className="text-blue-300 ml-1">
                                      {typeof value === 'string' ? value : JSON.stringify(value)}
                                    </span>
                                  </span>
                                ))}
                              </span>
                            )}
                          </p>
                          
                          {tool.result && (
                            <div className="mt-2 p-2 bg-slate-900/50 rounded text-xs text-slate-300 max-h-20 overflow-y-auto">
                              {typeof tool.result === 'string' 
                                ? tool.result.substring(0, 200) + (tool.result.length > 200 ? '...' : '')
                                : JSON.stringify(tool.result, null, 2).substring(0, 200) + '...'
                              }
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                );
              })}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  );
};

export default AnalysisProgress; 