import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  CheckCircle, 
  XCircle, 
  Mail, 
  Download, 
  RefreshCw, 
  TrendingUp, 
  TrendingDown, 
  Minus,
  Copy,
  ExternalLink
} from 'lucide-react';
import { AnalysisResult, EmailStatus } from '../types';

interface ResultsDisplayProps {
  result: AnalysisResult;
  emailStatus: EmailStatus | null;
  query: string;
  onReset: () => void;
}

const getRecommendationIcon = (recommendation?: string) => {
  switch (recommendation?.toUpperCase()) {
    case 'BUY': return TrendingUp;
    case 'SELL': return TrendingDown;
    case 'HOLD': return Minus;
    default: return TrendingUp;
  }
};

const getRecommendationColor = (recommendation?: string) => {
  switch (recommendation?.toUpperCase()) {
    case 'BUY': return 'text-green-400';
    case 'SELL': return 'text-red-400';
    case 'HOLD': return 'text-yellow-400';
    default: return 'text-blue-400';
  }
};

const ResultsDisplay: React.FC<ResultsDisplayProps> = ({ 
  result, 
  emailStatus, 
  query, 
  onReset 
}) => {
  const [copiedText, setCopiedText] = useState(false);

  const handleCopyResult = async () => {
    try {
      await navigator.clipboard.writeText(result.content);
      setCopiedText(true);
      setTimeout(() => setCopiedText(false), 2000);
    } catch (err) {
      console.error('Failed to copy text:', err);
    }
  };

  const RecommendationIcon = getRecommendationIcon(result.recommendation);

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-green-500/20 rounded-lg">
              <CheckCircle className="h-6 w-6 text-green-400" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-white">Analysis Complete</h2>
              <p className="text-slate-400">Investment research for: {query}</p>
            </div>
          </div>
          <button
            onClick={onReset}
            className="flex items-center space-x-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors"
          >
            <RefreshCw className="h-4 w-4" />
            <span>New Analysis</span>
          </button>
        </div>
      </motion.div>

      {/* Email Status */}
      {emailStatus && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className={`p-4 rounded-xl border ${
            emailStatus.sent 
              ? 'bg-green-900/20 border-green-500/30' 
              : 'bg-red-900/20 border-red-500/30'
          }`}
        >
          <div className="flex items-center space-x-3">
            <div className={`p-2 rounded-lg ${
              emailStatus.sent ? 'bg-green-500/20' : 'bg-red-500/20'
            }`}>
              {emailStatus.sent ? (
                <Mail className="h-4 w-4 text-green-400" />
              ) : (
                <XCircle className="h-4 w-4 text-red-400" />
              )}
            </div>
            <div className="flex-1">
              <h3 className={`font-medium ${
                emailStatus.sent ? 'text-green-200' : 'text-red-200'
              }`}>
                {emailStatus.sent ? 'Report Sent Successfully' : 'Email Delivery Failed'}
              </h3>
              <p className="text-sm text-slate-400">
                {emailStatus.sent 
                  ? `Delivered to ${emailStatus.recipient}${emailStatus.messageId ? ` • ID: ${emailStatus.messageId}` : ''}`
                  : emailStatus.error || 'Unknown error occurred'
                }
              </p>
            </div>
          </div>
        </motion.div>
      )}

      {/* Investment Recommendation Summary */}
      {result.recommendation && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6"
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Investment Recommendation</h3>
            {result.stockSymbol && (
              <span className="px-3 py-1 bg-blue-500/20 text-blue-300 rounded-full text-sm font-medium">
                {result.stockSymbol}
              </span>
            )}
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <RecommendationIcon className={`h-6 w-6 ${getRecommendationColor(result.recommendation)}`} />
              <span className={`text-xl font-bold ${getRecommendationColor(result.recommendation)}`}>
                {result.recommendation}
              </span>
            </div>
            
            {result.confidence && (
              <div className="flex items-center space-x-2">
                <span className="text-slate-400">Confidence:</span>
                <div className="w-24 bg-slate-700 rounded-full h-2">
                  <div 
                    className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full"
                    style={{ width: `${result.confidence * 100}%` }}
                  />
                </div>
                <span className="text-slate-300 text-sm">{Math.round(result.confidence * 100)}%</span>
              </div>
            )}
          </div>
        </motion.div>
      )}

      {/* Financial Metrics */}
      {result.financialMetrics && Object.keys(result.financialMetrics).length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6"
        >
          <h3 className="text-lg font-semibold text-white mb-4">Key Financial Metrics</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(result.financialMetrics).slice(0, 8).map(([key, value]) => (
              <div key={key} className="p-3 bg-slate-700/30 rounded-lg">
                <div className="text-sm text-slate-400 capitalize">
                  {key.replace(/_/g, ' ')}
                </div>
                <div className="text-lg font-medium text-white">
                  {typeof value === 'number' ? value.toFixed(2) : String(value)}
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {/* Analysis Content */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-xl p-6"
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-white">Detailed Analysis</h3>
          <div className="flex items-center space-x-2">
            <button
              onClick={handleCopyResult}
              className="flex items-center space-x-2 px-3 py-1 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors text-sm"
            >
              <Copy className="h-3 w-3" />
              <span>{copiedText ? 'Copied!' : 'Copy'}</span>
            </button>
          </div>
        </div>
        
        <div className="bg-slate-900/50 rounded-lg p-4 max-h-96 overflow-y-auto">
          <div className="prose prose-invert prose-sm max-w-none">
            {result.content.split('\n').map((paragraph, index) => {
              if (paragraph.trim().startsWith('###')) {
                return (
                  <h3 key={index} className="text-lg font-semibold text-white mt-6 mb-3 first:mt-0">
                    {paragraph.replace('###', '').trim()}
                  </h3>
                );
              } else if (paragraph.trim().startsWith('##')) {
                return (
                  <h2 key={index} className="text-xl font-semibold text-white mt-8 mb-4 first:mt-0">
                    {paragraph.replace('##', '').trim()}
                  </h2>
                );
              } else if (paragraph.trim().startsWith('**') && paragraph.trim().endsWith('**')) {
                return (
                  <p key={index} className="font-semibold text-blue-300 mt-4 mb-2">
                    {paragraph.replace(/\*\*/g, '').trim()}
                  </p>
                );
              } else if (paragraph.trim().startsWith('- ')) {
                return (
                  <li key={index} className="text-slate-300 ml-4">
                    {paragraph.replace('- ', '')}
                  </li>
                );
              } else if (paragraph.trim()) {
                return (
                  <p key={index} className="text-slate-300 mb-3">
                    {paragraph}
                  </p>
                );
              }
              return null;
            })}
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default ResultsDisplay; 