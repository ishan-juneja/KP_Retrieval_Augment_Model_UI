/**
 * API client for communicating with the FastAPI backend
 * Provides typed methods for all API endpoints
 */

import { 
  ChatRequest, 
  ChatResponse, 
  ChatSession, 
  QueryAnalysisResult,
  FilterParams,
  PaginatedResponse,
  APIResponse,
  BatchJob
} from '@/types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

/**
 * Generic API request function with error handling
 */
async function apiRequest<T>(
  endpoint: string, 
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`
  
  const defaultHeaders = {
    'Content-Type': 'application/json',
  }

  const config: RequestInit = {
    headers: { ...defaultHeaders, ...options.headers },
    ...options,
  }

  try {
    const response = await fetch(url, config)
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ 
        error: `HTTP ${response.status}: ${response.statusText}` 
      }))
      throw new Error(errorData.error || errorData.message || `Request failed with status ${response.status}`)
    }

    return await response.json()
  } catch (error) {
    console.error(`API request failed: ${url}`, error)
    throw error
  }
}

/**
 * Chat API functions
 */
export const chatApi = {
  /**
   * Send a query to the chat endpoint
   */
  async sendQuery(request: ChatRequest): Promise<ChatResponse> {
    return apiRequest<ChatResponse>('/api/v1/chat/query', {
      method: 'POST',
      body: JSON.stringify(request),
    })
  },

  /**
   * List chat sessions
   */
  async listSessions(limit = 50, offset = 0): Promise<ChatSession[]> {
    return apiRequest<ChatSession[]>(`/api/v1/chat/sessions?limit=${limit}&offset=${offset}`)
  },

  /**
   * Create a new chat session
   */
  async createSession(sessionName?: string): Promise<ChatSession> {
    return apiRequest<ChatSession>('/api/v1/chat/sessions', {
      method: 'POST',
      body: JSON.stringify({ session_name: sessionName }),
    })
  },

  /**
   * Get messages for a session
   */
  async getSessionMessages(sessionId: string, limit = 100, offset = 0) {
    return apiRequest(`/api/v1/chat/sessions/${sessionId}/messages?limit=${limit}&offset=${offset}`)
  },

  /**
   * Delete a chat session
   */
  async deleteSession(sessionId: string): Promise<APIResponse> {
    return apiRequest<APIResponse>(`/api/v1/chat/sessions/${sessionId}`, {
      method: 'DELETE',
    })
  },

  /**
   * Fetch a single chat session by id
   */
  async getSession(sessionId: string): Promise<ChatSession> {
    return apiRequest<ChatSession>(`/api/v1/chat/sessions/${sessionId}`)
  },

  /**
   * Get query analysis for a session
   */
  async getSessionAnalysis(sessionId: string): Promise<QueryAnalysisResult[]> {
    return apiRequest<QueryAnalysisResult[]>(`/api/v1/chat/sessions/${sessionId}/analysis`)
  },
}

/**
 * Analysis API functions
 */
export const analysisApi = {
  /**
   * Get paginated query analysis results with filtering
   */
  async getQueryResults(filters: Partial<FilterParams> = {}): Promise<PaginatedResponse<QueryAnalysisResult>> {
    const params = new URLSearchParams()
    
    // Add filter parameters
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        if (Array.isArray(value)) {
          value.forEach(v => params.append(key, String(v)))
        } else {
          params.set(key, String(value))
        }
      }
    })

    return apiRequest<PaginatedResponse<QueryAnalysisResult>>(
      `/api/v1/analysis/queries?${params.toString()}`
    )
  },

  /**
   * Export query analysis results
   */
  async exportResults(filters: Partial<FilterParams> = {}): Promise<Blob> {
    const params = new URLSearchParams()
    
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        params.set(key, String(value))
      }
    })

    const response = await fetch(`${API_BASE_URL}/api/v1/analysis/export?${params.toString()}`)
    
    if (!response.ok) {
      throw new Error('Export failed')
    }

    return response.blob()
  },
}

/**
 * Batch API functions
 */
export const batchApi = {
  /**
   * Upload a file for batch processing
   */
  async uploadFile(filename: string, fileContent: string, namespace?: string, topK?: number) {
    const body = {
      filename,
      file_content: fileContent, // base64 string
      namespace: namespace || 'knowledge-articles',
      top_k: topK || 5,
    }
    return apiRequest<BatchJob>("/api/v1/batch/upload", {
      method: 'POST',
      body: JSON.stringify(body),
    })
  },

  async listJobs() {
    return apiRequest<BatchJob[]>("/api/v1/batch/jobs")
  },

  async getJobStatus(jobId: string) {
    return apiRequest<BatchJob>(`/api/v1/batch/jobs/${jobId}/status`)
  },
}

/**
 * Articles API functions
 */
export const articlesApi = {
  /**
   * List articles
   */
  async listArticles(limit = 50, offset = 0) {
    return apiRequest(`/api/v1/articles?limit=${limit}&offset=${offset}`)
  },

  /**
   * Get article insights
   */
  async getArticleInsights(articleId: string) {
    return apiRequest(`/api/v1/articles/${articleId}/insights`)
  },

  /**
   * Re-embed an article
   */
  async reEmbedArticle(articleId: string): Promise<APIResponse> {
    return apiRequest<APIResponse>(`/api/v1/articles/${articleId}/re-embed`, {
      method: 'POST',
    })
  },
}

/**
 * Diagnostics API functions
 */
export const diagnosticsApi = {
  /**
   * Generate test cases for an article
   */
  async generateTestCases(articleId: string): Promise<APIResponse> {
    return apiRequest<APIResponse>(`/api/v1/diagnostics/articles/${articleId}/generate-tests`, {
      method: 'POST',
    })
  },

  /**
   * Run diagnostic tests for an article
   */
  async runTests(articleId: string): Promise<APIResponse> {
    return apiRequest<APIResponse>(`/api/v1/diagnostics/articles/${articleId}/run-tests`, {
      method: 'POST',
    })
  },
}

/**
 * Health check
 */
export const healthApi = {
  /**
   * Check API health
   */
  async checkHealth() {
    return apiRequest('/health')
  },
} 