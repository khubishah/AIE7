import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Send, Mail, TrendingUp } from 'lucide-react';

interface QueryFormProps {
  onSubmit: (query: string, email: string) => void;
  disabled: boolean;
  defaultEmail: string;
}

const QueryForm: React.FC<QueryFormProps> = ({ onSubmit, disabled, defaultEmail }) => {
  const [query, setQuery] = useState('');
  const [email, setEmail] = useState(defaultEmail);
  const [isValid, setIsValid] = useState(false);

  const handleQueryChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const value = e.target.value;
    setQuery(value);
    setIsValid(value.trim().length > 0 && email.trim().length > 0);
  };

  const handleEmailChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setEmail(value);
    setIsValid(query.trim().length > 0 && value.trim().length > 0);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (isValid && !disabled) {
      onSubmit(query.trim(), email.trim());
    }
  };

  const exampleQueries = [
    "Analyze Tesla (TSLA) stock performance",
    "Should I invest in Apple (AAPL)?",
    "Microsoft financial outlook and recommendation",
    "Is NVIDIA overvalued right now?",
  ];

  const handleExampleClick = (exampleQuery: string) => {
    setQuery(exampleQuery);
    setIsValid(exampleQuery.length > 0 && email.trim().length > 0);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Query Input */}
      <div>
        <label htmlFor="query" className="block text-sm font-medium text-slate-300 mb-2">
          Investment Query
        </label>
        <textarea
          id="query"
          value={query}
          onChange={handleQueryChange}
          disabled={disabled}
          placeholder="Enter your investment question or stock ticker..."
          className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          rows={4}
        />
      </div>

      {/* Example Queries */}
      {!disabled && query.length === 0 && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          className="space-y-2"
        >
          <p className="text-sm text-slate-400">Try these examples:</p>
          <div className="grid grid-cols-1 gap-2">
            {exampleQueries.map((example, index) => (
              <button
                key={index}
                type="button"
                onClick={() => handleExampleClick(example)}
                className="text-left p-3 bg-slate-700/30 hover:bg-slate-700/50 rounded-lg text-sm text-slate-300 hover:text-white transition-colors"
              >
                <TrendingUp className="h-3 w-3 inline mr-2 text-blue-400" />
                {example}
              </button>
            ))}
          </div>
        </motion.div>
      )}

      {/* Email Input */}
      <div>
        <label htmlFor="email" className="block text-sm font-medium text-slate-300 mb-2">
          Email for Report Delivery
        </label>
        <div className="relative">
          <Mail className="absolute left-3 top-3 h-5 w-5 text-slate-400" />
          <input
            id="email"
            type="email"
            value={email}
            onChange={handleEmailChange}
            disabled={disabled}
            placeholder="your.email@example.com"
            className="w-full pl-10 pr-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          />
        </div>
      </div>

      {/* Submit Button */}
      <motion.button
        type="submit"
        disabled={!isValid || disabled}
        whileHover={isValid && !disabled ? { scale: 1.02 } : {}}
        whileTap={isValid && !disabled ? { scale: 0.98 } : {}}
        className={`w-full flex items-center justify-center space-x-2 py-3 px-6 rounded-lg font-medium transition-all ${
          isValid && !disabled
            ? 'bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white shadow-lg hover:shadow-xl'
            : 'bg-slate-700 text-slate-400 cursor-not-allowed'
        }`}
      >
        {disabled ? (
          <>
            <div className="w-4 h-4 border-2 border-slate-400 border-t-transparent rounded-full animate-spin" />
            <span>Analyzing...</span>
          </>
        ) : (
          <>
            <Send className="h-4 w-4" />
            <span>Start Analysis</span>
          </>
        )}
      </motion.button>

      {/* Info */}
      <div className="text-xs text-slate-400 space-y-1">
        <p>• Analysis results will be emailed to the provided address</p>
        <p>• Reports include financial metrics, market sentiment, and recommendations</p>
        <p>• Powered by LangGraph and real-time financial data</p>
      </div>
    </form>
  );
};

export default QueryForm; 