export interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, any>;
  result?: any;
  timestamp: Date;
  status: 'pending' | 'completed' | 'error';
}

export interface EmailStatus {
  sent: boolean;
  recipient?: string;
  messageId?: string;
  subject?: string;
  error?: string;
}

export interface AnalysisResult {
  content: string;
  stockSymbol?: string;
  financialMetrics?: Record<string, any>;
  recommendation?: 'BUY' | 'SELL' | 'HOLD';
  confidence?: number;
}

export interface AnalysisState {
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

export interface AgentUpdate {
  type: 'node_update' | 'tool_call' | 'result' | 'email_status' | 'progress' | 'error' | 'complete';
  node?: string;
  toolCall?: ToolCall;
  result?: AnalysisResult;
  emailStatus?: EmailStatus;
  progress?: number;
  error?: string;
  isComplete?: boolean;
}

export interface WebSocketMessage {
  type: 'start_analysis';
  query: string;
  userEmail: string;
}

export interface WebSocketHookProps {
  onUpdate: (update: AgentUpdate) => void;
} 