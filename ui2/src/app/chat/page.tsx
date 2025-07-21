/**
 * Main Chat Page with Integrated Functionality
 * 
 * This page combines:
 * - Real-time chat interface
 * - Query history/analysis table  
 * - Batch processing
 * - Article diagnostics
 * - Analytics overview
 * 
 * All functionality is integrated into a single interface with tabs
 */

'use client'

import { useState, useEffect, useRef } from 'react'
import { 
  Send, 
  MessageSquare, 
  BarChart3, 
  Upload, 
  TestTube,
  History,
  Settings,
  Download,
  Filter,
  Search
} from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

import { chatApi } from '@/lib/api'
import { 
  ChatRequest, 
  ChatResponse, 
  ChatSession, 
  ChatMessage,
  QueryAnalysisResult 
} from '@/types'
import { cn, formatRelativeTime, getDiagnosisColor } from '@/lib/utils'

// Tab configuration
const TABS = [
  { id: 'chat', label: 'Chat', icon: MessageSquare },
  { id: 'history', label: 'Query History', icon: History },
  { id: 'batch', label: 'Batch Processing', icon: Upload },
  { id: 'diagnostics', label: 'Diagnostics', icon: TestTube },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
]

interface ChatPageState {
  currentSession: ChatSession | null
  messages: ChatMessage[]
  queryAnalysis: QueryAnalysisResult[]
  isLoading: boolean
  error: string | null
}

export default function ChatPage() {
  // State management
  const [activeTab, setActiveTab] = useState('chat')
  const [query, setQuery] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [chatState, setChatState] = useState<ChatPageState>({
    currentSession: null,
    messages: [],
    queryAnalysis: [],
    isLoading: false,
    error: null
  })

  // Refs for auto-scrolling
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const chatInputRef = useRef<HTMLTextAreaElement>(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatState.messages])

  // Focus chat input when switching to chat tab
  useEffect(() => {
    if (activeTab === 'chat') {
      chatInputRef.current?.focus()
    }
  }, [activeTab])

  // Initialize chat session on mount
  useEffect(() => {
    initializeChatSession()
  }, [])

  /**
   * Initialize or create a new chat session
   */
  const initializeChatSession = async () => {
    try {
      setChatState(prev => ({ ...prev, isLoading: true, error: null }))
      
      // Create a new session
      const session = await chatApi.createSession()
      
      setChatState(prev => ({
        ...prev,
        currentSession: session,
        messages: [],
        isLoading: false
      }))
    } catch (error) {
      setChatState(prev => ({
        ...prev,
        error: 'Failed to initialize chat session',
        isLoading: false
      }))
    }
  }

  /**
   * Submit a chat query
   */
  const handleSubmitQuery = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!query.trim() || isSubmitting || !chatState.currentSession) {
      return
    }

    setIsSubmitting(true)
    
    try {
      // Add user message to UI immediately
      const userMessage: ChatMessage = {
        id: Date.now().toString(),
        session_id: chatState.currentSession.id,
        role: 'user',
        content: query.trim(),
        created_at: new Date().toISOString()
      }

      setChatState(prev => ({
        ...prev,
        messages: [...prev.messages, userMessage]
      }))

      // Clear input
      setQuery('')

      // Send to API
      const request: ChatRequest = {
        query: query.trim(),
        session_id: chatState.currentSession.id,
        top_k: 5,
        namespace: 'knowledge-articles'
      }

      const response = await chatApi.sendQuery(request)

      // Add assistant response
      const assistantMessage: ChatMessage = {
        id: response.message_id,
        session_id: response.session_id,
        role: 'assistant',
        content: response.answer,
        retrieval_context: response.context,
        created_at: new Date().toISOString()
      }

      setChatState(prev => ({
        ...prev,
        messages: [...prev.messages, assistantMessage]
      }))

      // Load updated analysis data
      await loadSessionAnalysis(response.session_id)

    } catch (error) {
      setChatState(prev => ({
        ...prev,
        error: 'Failed to send message. Please try again.'
      }))
    } finally {
      setIsSubmitting(false)
    }
  }

  /**
   * Load session analysis data
   */
  const loadSessionAnalysis = async (sessionId: string) => {
    try {
      const analysis = await chatApi.getSessionAnalysis(sessionId)
      setChatState(prev => ({
        ...prev,
        queryAnalysis: analysis
      }))
    } catch (error) {
      console.error('Failed to load session analysis:', error)
    }
  }

  /**
   * Handle keyboard shortcuts
   */
  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmitQuery(e as any)
    }
  }

  return (
    <div className="min-h-screen bg-light_gray flex flex-col">
      {/* Page Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-hierarchy-h1">Chat Playground</h1>
            </div>
            {chatState.currentSession && (
              <div className="text-right">
                <div className="text-hierarchy-caption">Current Session</div>
                <div className="font-medium text-primary">{chatState.currentSession.session_name}</div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 max-w-7xl mx-auto w-full px-6 py-6 flex flex-col">
        {/* Chat Interface */}
        <div className="mb-8">
          <div className="card-base h-96 flex flex-col">
            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
              {chatState.messages.length === 0 ? (
                <div className="text-center text-text-secondary py-12">
                  <MessageSquare className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p className="text-hierarchy-body">Start a conversation by typing your question below</p>
                  <p className="text-hierarchy-caption mt-2">Try asking about Kaiser Permanente policies or procedures</p>
                </div>
              ) : (
                <>
                  {chatState.messages.map((message) => (
                    <motion.div
                      key={message.id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className={cn(
                        "flex",
                        message.role === 'user' ? 'justify-end' : 'justify-start'
                      )}
                    >
                      <div
                        className={cn(
                          "max-w-[80%] rounded-lg px-4 py-3",
                          message.role === 'user'
                            ? 'bg-secondary text-white'
                            : 'bg-white border border-gray-200'
                        )}
                      >
                        <div className="text-hierarchy-body">{message.content}</div>
                        {message.created_at && (
                          <div
                            className={cn(
                              "text-xs mt-2",
                              message.role === 'user' ? 'text-blue-100' : 'text-text-secondary'
                            )}
                          >
                            {formatRelativeTime(message.created_at)}
                          </div>
                        )}
                      </div>
                    </motion.div>
                  ))}
                  <div ref={messagesEndRef} />
                </>
              )}
            </div>

            {/* Input Area */}
            <div className="border-t border-gray-200 p-4">
              <form onSubmit={handleSubmitQuery} className="flex gap-3">
                <textarea
                  ref={chatInputRef}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Ask me anything about Kaiser Permanente..."
                  className="flex-1 resize-none border border-gray-300 rounded-lg px-4 py-3 focus:ring-2 focus:ring-secondary focus:border-transparent"
                  rows={2}
                  disabled={isSubmitting || !chatState.currentSession}
                />
                <button
                  type="submit"
                  disabled={!query.trim() || isSubmitting || !chatState.currentSession}
                  className={cn(
                    "px-6 py-3 rounded-lg font-medium transition-colors flex items-center gap-2",
                    "bg-secondary text-white hover:bg-primary disabled:opacity-50 disabled:cursor-not-allowed"
                  )}
                >
                  <Send className="h-4 w-4" />
                  {isSubmitting ? 'Sending...' : 'Send'}
                </button>
              </form>
              
              {chatState.error && (
                <div className="mt-3 text-sm text-red-600 bg-red-50 px-3 py-2 rounded">
                  {chatState.error}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Tabbed Interface */}
        <div className="flex-1">
          {/* Tab Navigation */}
          <div className="border-b border-gray-200 mb-6">
            <nav className="flex space-x-8">
              {TABS.map((tab) => {
                const Icon = tab.icon
                const isActive = activeTab === tab.id
                
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={cn(
                      "flex items-center gap-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors",
                      isActive
                        ? "border-primary text-primary"
                        : "border-transparent text-text-secondary hover:text-text-primary hover:border-gray-300"
                    )}
                  >
                    <Icon className="h-4 w-4" />
                    {tab.label}
                    {/* Show badges for different tabs */}
                    {tab.id === 'history' && chatState.queryAnalysis.length > 0 && (
                      <span className="bg-secondary text-white text-xs px-2 py-1 rounded-full">
                        {chatState.queryAnalysis.length}
                      </span>
                    )}
                  </button>
                )
              })}
            </nav>
          </div>

          {/* Tab Content */}
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="min-h-[400px]"
            >
              {activeTab === 'history' && (
                <QueryHistoryTab 
                  queryAnalysis={chatState.queryAnalysis}
                  onLoadMore={() => loadSessionAnalysis(chatState.currentSession?.id || '')}
                />
              )}
              
              {activeTab === 'batch' && <BatchProcessingTab />}
              
              {activeTab === 'diagnostics' && <DiagnosticsTab />}
              
              {activeTab === 'analytics' && (
                <AnalyticsTab queryAnalysis={chatState.queryAnalysis} />
              )}
            </motion.div>
          </AnimatePresence>
        </div>
      </div>
    </div>
  )
}

/**
 * Query History Tab Component
 */
function QueryHistoryTab({ 
  queryAnalysis, 
  onLoadMore 
}: { 
  queryAnalysis: QueryAnalysisResult[]
  onLoadMore: () => void 
}) {
  const [searchTerm, setSearchTerm] = useState('')
  const [filterDiagnosis, setFilterDiagnosis] = useState<string>('all')

  // Filter results based on search and diagnosis
  const filteredResults = queryAnalysis.filter(result => {
    const matchesSearch = searchTerm === '' || 
      result.user_query.toLowerCase().includes(searchTerm.toLowerCase()) ||
      result.llm_answer?.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesDiagnosis = filterDiagnosis === 'all' || 
      result.query_diagnosis === filterDiagnosis

    return matchesSearch && matchesDiagnosis
  })

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-hierarchy-h3">Query Analysis History</h3>
        <div className="flex items-center gap-4">
          {/* Search */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search queries..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary focus:border-transparent"
            />
          </div>
          
          {/* Filter */}
          <select
            value={filterDiagnosis}
            onChange={(e) => setFilterDiagnosis(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary focus:border-transparent"
          >
            <option value="all">All Diagnoses</option>
            <option value="resolved">Resolved</option>
            <option value="unclear_query">Unclear Query</option>
            <option value="kb_missing">KB Missing</option>
            <option value="both_possible">Both Possible</option>
          </select>
        </div>
      </div>

      {filteredResults.length === 0 ? (
        <div className="card-base text-center py-12">
          <History className="h-12 w-12 mx-auto mb-4 text-gray-400" />
          <p className="text-hierarchy-body text-text-secondary">No query analysis results yet</p>
          <p className="text-hierarchy-caption mt-2">Send some messages to see analysis data here</p>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredResults.map((result) => (
            <div key={result.id} className="card-base">
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <h4 className="font-medium text-text-primary mb-2">{result.user_query}</h4>
                  <div className="flex items-center gap-4 text-sm">
                    <span className="text-text-secondary">
                      Score: {result.top_score?.toFixed(3) || 'N/A'}
                    </span>
                    <span className={cn("px-2 py-1 rounded-full text-xs font-medium", getDiagnosisColor(result.query_diagnosis || 'uncertain'))}>
                      {result.query_diagnosis?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}
                    </span>
                    {result.created_at && (
                      <span className="text-text-secondary">
                        {formatRelativeTime(result.created_at)}
                      </span>
                    )}
                  </div>
                </div>
              </div>
              
              {result.llm_answer && (
                <div className="bg-light_gray rounded-lg p-3 mt-3">
                  <div className="text-sm text-text-primary">{result.llm_answer}</div>
                </div>
              )}
              
              {result.kb_recommendation && (
                <details className="mt-3">
                  <summary className="text-sm font-medium text-secondary cursor-pointer">
                    View Recommendation
                  </summary>
                  <div className="mt-2 text-sm text-text-secondary">{result.kb_recommendation}</div>
                </details>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

/**
 * Batch Processing Tab Component (Stub)
 */
function BatchProcessingTab() {
  return (
    <div>
      <h3 className="text-hierarchy-h3 mb-6">Batch Processing</h3>
      <div className="card-base text-center py-12">
        <Upload className="h-12 w-12 mx-auto mb-4 text-gray-400" />
        <p className="text-hierarchy-body text-text-secondary">Batch processing functionality</p>
        <p className="text-hierarchy-caption mt-2">Upload CSV files to process multiple queries at once</p>
        <button className="mt-4 px-6 py-2 bg-secondary text-white rounded-lg hover:bg-primary transition-colors">
          Coming Soon
        </button>
      </div>
    </div>
  )
}

/**
 * Diagnostics Tab Component (Stub)
 */
function DiagnosticsTab() {
  return (
    <div>
      <h3 className="text-hierarchy-h3 mb-6">Article Diagnostics</h3>
      <div className="card-base text-center py-12">
        <TestTube className="h-12 w-12 mx-auto mb-4 text-gray-400" />
        <p className="text-hierarchy-body text-text-secondary">Article diagnostic testing</p>
        <p className="text-hierarchy-caption mt-2">Generate and run test cases for knowledge articles</p>
        <button className="mt-4 px-6 py-2 bg-secondary text-white rounded-lg hover:bg-primary transition-colors">
          Coming Soon
        </button>
      </div>
    </div>
  )
}

/**
 * Analytics Tab Component
 */
function AnalyticsTab({ queryAnalysis }: { queryAnalysis: QueryAnalysisResult[] }) {
  // Calculate basic analytics
  const totalQueries = queryAnalysis.length
  const avgScore = queryAnalysis.length > 0 
    ? queryAnalysis.reduce((sum, q) => sum + (q.top_score || 0), 0) / queryAnalysis.length 
    : 0
  const resolvedCount = queryAnalysis.filter(q => q.query_diagnosis === 'resolved').length
  const resolvedPercentage = totalQueries > 0 ? (resolvedCount / totalQueries) * 100 : 0

  return (
    <div>
      <h3 className="text-hierarchy-h3 mb-6">Session Analytics</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="card-base text-center">
          <div className="text-2xl font-bold text-primary mb-2">{totalQueries}</div>
          <div className="text-hierarchy-caption">Total Queries</div>
        </div>
        
        <div className="card-base text-center">
          <div className="text-2xl font-bold text-primary mb-2">{avgScore.toFixed(3)}</div>
          <div className="text-hierarchy-caption">Avg Score</div>
        </div>
        
        <div className="card-base text-center">
          <div className="text-2xl font-bold text-primary mb-2">{resolvedCount}</div>
          <div className="text-hierarchy-caption">Resolved</div>
        </div>
        
        <div className="card-base text-center">
          <div className="text-2xl font-bold text-primary mb-2">{resolvedPercentage.toFixed(1)}%</div>
          <div className="text-hierarchy-caption">Success Rate</div>
        </div>
      </div>

      {totalQueries === 0 ? (
        <div className="card-base text-center py-12">
          <BarChart3 className="h-12 w-12 mx-auto mb-4 text-gray-400" />
          <p className="text-hierarchy-body text-text-secondary">No analytics data yet</p>
          <p className="text-hierarchy-caption mt-2">Send some queries to see performance analytics</p>
        </div>
      ) : (
        <div className="card-base">
          <h4 className="text-hierarchy-body font-medium mb-4">Recent Performance</h4>
          <div className="space-y-2">
            {queryAnalysis.slice(-5).map((result, index) => (
              <div key={result.id} className="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
                <div className="flex-1 truncate">
                  <div className="text-sm font-medium truncate">{result.user_query}</div>
                  <div className="text-xs text-text-secondary">{formatRelativeTime(result.created_at || '')}</div>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-sm font-medium">{result.top_score?.toFixed(3) || 'N/A'}</div>
                  <span className={cn("px-2 py-1 rounded-full text-xs font-medium", getDiagnosisColor(result.query_diagnosis || 'uncertain'))}>
                    {result.query_diagnosis?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
} 