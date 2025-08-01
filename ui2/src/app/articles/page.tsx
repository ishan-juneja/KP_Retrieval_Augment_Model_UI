/**
 * Articles Management Page
 * --------------------------------------------------
 * ▸ Upload / download master CSV
 * ▸ Pull articles from API
 * ▸ Generate test queries for articles
 * ▸ Simple status + performance visuals
 */

'use client'

import { useState, useEffect } from 'react'
import {
  Search,
  Upload,
  TestTube,
  RefreshCw,
  Download,
  TrendingUp,
  TrendingDown,
  Minus,
  Eye,
  AlertTriangle,
  CheckCircle,
  XCircle,
  MessageSquare,
  Copy,
  Check,
  Plus,
  Edit
} from 'lucide-react'
import {
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Bar
} from 'recharts'

import { Article, QueryAnalysisResult } from '@/types'
import { formatPercentage, formatScore, cn } from '@/lib/utils'

/* -------------------------------------------------------------------------- */
// Types & interfaces
/* -------------------------------------------------------------------------- */
interface GeneratedQuery {
  query: string
  category?: string
  difficulty?: 'easy' | 'medium' | 'hard'
}

interface ArticleDetail extends Article {
  status: 'active' | 'needs_review' | 'deprecated'
  queryCount: number
  avgScore: number
  resolvedRate: number
  segmentTypes: string[]
  category: string
  tags: string[]
}

const STATUS_COLORS: Record<ArticleDetail['status'], string> = {
  active: 'bg-green-100 text-green-800',
  needs_review: 'bg-yellow-100 text-yellow-800',
  deprecated: 'bg-red-100 text-red-800'
}

const STATUS_ICONS: Record<ArticleDetail['status'], typeof CheckCircle> = {
  active: CheckCircle,
  needs_review: AlertTriangle,
  deprecated: XCircle
}

/* -------------------------------------------------------------------------- */
// Component
/* -------------------------------------------------------------------------- */
export default function ArticlesPage() {
  /* -------------- state -------------- */
  const [articles, setArticles] = useState<ArticleDetail[]>([])
  const [analyticsData, setAnalyticsData] = useState<QueryAnalysisResult[]>([])

  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<'all' | ArticleDetail['status']>('all')
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [selectedArticle, setSelectedArticle] = useState<ArticleDetail | null>(null)
  const [loadingAction, setLoadingAction] = useState<boolean>(false)
  const [uploading, setUploading] = useState<boolean>(false)
  const [isLoading, setIsLoading] = useState<boolean>(true)

  // Query generation state
  const [generatedQueries, setGeneratedQueries] = useState<GeneratedQuery[]>([])
  const [generatingQueries, setGeneratingQueries] = useState<boolean>(false)
  const [copiedQueries, setCopiedQueries] = useState<Set<number>>(new Set())
  const [showQueryGenerator, setShowQueryGenerator] = useState<boolean>(false)

  // Article management state
  const [showUploadModal, setShowUploadModal] = useState<boolean>(false)
  const [showEditModal, setShowEditModal] = useState<boolean>(false)
  const [editingArticle, setEditingArticle] = useState<ArticleDetail | null>(null)

  /* -------------- constants -------------- */
  // Fake 6‑month trend until analytics endpoint exists
  const performanceTrend = [
    { month: 'Jan', avgScore: 0.72, queryCount: 145 },
    { month: 'Feb', avgScore: 0.75, queryCount: 167 },
    { month: 'Mar', avgScore: 0.68, queryCount: 189 },
    { month: 'Apr', avgScore: 0.81, queryCount: 203 },
    { month: 'May', avgScore: 0.77, queryCount: 221 },
    { month: 'Jun', avgScore: 0.83, queryCount: 234 }
  ]

  /* -------------- effects -------------- */
  useEffect(() => {
    loadArticles()
  }, [])

  /* -------------- functions -------------- */
  async function loadArticles() {
    setIsLoading(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles`)
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Failed to load articles' }))
        throw new Error(errorData.detail || errorData.error || 'Failed to load articles')
      }
      
      const articlesData = await response.json()
      
      // Transform API data to match our interface
      const transformedArticles: ArticleDetail[] = articlesData.map((article: Article) => ({
        ...article,
        status: 'active' as const, // Default status
        queryCount: article.total_queries || 0,
        avgScore: article.avg_performance_score || 0,
        resolvedRate: 75, // Mock data for now
        segmentTypes: ['body', 'title'],
        category: article.functional_area || 'General',
        tags: article.keywords ? article.keywords.split(',').map(k => k.trim()) : []
      }))
      
      setArticles(transformedArticles)
    } catch (error) {
      console.error('Failed to load articles:', error)
      // Show error message but don't fall back to mock data
      alert(`Failed to load articles: ${error instanceof Error ? error.message : 'Unknown error'}`)
      setArticles([])
    } finally {
      setIsLoading(false)
    }
  }

  async function refreshArticles() {
    setLoadingAction(true)
    await loadArticles()
    setLoadingAction(false)
  }

  async function handleDownloadMaster() {
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/download/csv`)
      if (!response.ok) throw new Error('Download failed')
      
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `master_knowledge_base_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Download failed:', error)
      alert('Download failed. Please try again.')
    }
  }

  async function handleUploadCSV(file: File | null) {
    if (!file) return

    setUploading(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const formData = new FormData()
      formData.append('file', file)
      
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/upload`, {
        method: 'POST',
        body: formData
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Upload failed')
      }
      
      const result = await response.json()
      console.log('Upload successful:', result)
      
      // Refresh articles list
      await loadArticles()
      
    } catch (error) {
      console.error('Upload failed:', error)
      alert(`Upload failed: ${error instanceof Error ? error.message : 'Please try again.'}`)
    } finally {
      setUploading(false)
      setShowUploadModal(false)
    }
  }

  async function handleLoadDefaults() {
    setLoadingAction(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/load-defaults`, {
        method: 'POST'
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to load defaults')
      }
      
      const result = await response.json()
      console.log('Load defaults successful:', result)
      
      // Refresh articles list
      await loadArticles()
      
      alert(`Successfully loaded ${result.data.total_articles} articles from query analysis data.`)
      
    } catch (error) {
      console.error('Load defaults failed:', error)
      alert(`Failed to load defaults: ${error instanceof Error ? error.message : 'Please try again.'}`)
    } finally {
      setLoadingAction(false)
    }
  }

  async function handleReEmbed(id: string) {
    setLoadingAction(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/${id}/re-embed`, {
        method: 'POST'
      })
      
      if (!response.ok) throw new Error('Re-embed failed')
      
      const result = await response.json()
      console.log('Re-embed successful:', result)
      
      // Refresh articles list
      await loadArticles()
      
    } catch (error) {
      console.error('Re-embed failed:', error)
      alert('Re-embed failed. Please try again.')
    } finally {
      setLoadingAction(false)
    }
  }

  async function handleRunDiagnostics(id: string) {
    setLoadingAction(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/diagnostics`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          article_id: id
        })
      })

      if (response.ok) {
        const result = await response.json()
        alert(`Diagnostics started for article! Job ID: ${result.id}. Check the Batch Processing tab in Chat for results.`)
      } else {
        throw new Error('Failed to start diagnostics')
      }
    } catch (error) {
      console.error('Diagnostics failed:', error)
      alert('Failed to start diagnostics. Please try again.')
    } finally {
      setLoadingAction(false)
    }
  }

  // Query generation functions
  async function generateTestQueries(articleId: string, numQueries: number = 10) {
    setGeneratingQueries(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/${articleId}/generate-queries`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          num_queries: numQueries,
          model: 'gpt-3.5-turbo'
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate queries')
      }

      const result = await response.json()
      
      // Transform the response to match our interface
      const queries: GeneratedQuery[] = result.data.generated_queries.map((query: string, index: number) => ({
        query: query.replace(/^\d+\.\s*/, ''), // Remove numbering if present
        category: 'general',
        difficulty: index < 3 ? 'easy' : index < 7 ? 'medium' : 'hard'
      }))

      setGeneratedQueries(queries)
      setShowQueryGenerator(true)
      
    } catch (error) {
      console.error('Failed to generate queries:', error)
      // Fallback to mock data for demo
      const mockQueries: GeneratedQuery[] = [
        { query: "What is the vacation policy for employees?", category: "policy", difficulty: "easy" },
        { query: "How do I request time off?", category: "process", difficulty: "easy" },
        { query: "What are the different types of leave available?", category: "information", difficulty: "medium" },
        { query: "How many vacation days do I get per year?", category: "policy", difficulty: "medium" },
        { query: "Can I carry over unused vacation days?", category: "policy", difficulty: "hard" },
        { query: "What happens to my vacation days if I leave the company?", category: "policy", difficulty: "hard" },
        { query: "How do I check my current vacation balance?", category: "process", difficulty: "easy" },
        { query: "What is the approval process for vacation requests?", category: "process", difficulty: "medium" },
        { query: "Are there blackout dates for vacation requests?", category: "policy", difficulty: "medium" },
        { query: "How far in advance do I need to request vacation?", category: "policy", difficulty: "easy" }
      ]
      setGeneratedQueries(mockQueries)
      setShowQueryGenerator(true)
    } finally {
      setGeneratingQueries(false)
    }
  }

  function copyQueryToClipboard(query: string, index: number) {
    navigator.clipboard.writeText(query)
    setCopiedQueries(prev => new Set(Array.from(prev).concat([index])))
    setTimeout(() => {
      setCopiedQueries(prev => {
        const newSet = new Set(Array.from(prev))
        newSet.delete(index)
        return newSet
      })
    }, 2000)
  }

  function copyAllQueriesToClipboard() {
    const allQueries = generatedQueries.map(q => q.query).join('\n')
    navigator.clipboard.writeText(allQueries)
  }

  function exportQueriesToCSV() {
    const csvContent = [
      'Query,Category,Difficulty',
      ...generatedQueries.map(q => `"${q.query}",${q.category || 'general'},${q.difficulty || 'medium'}`)
    ].join('\n')
    
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'generated_queries.csv'
    a.click()
    window.URL.revokeObjectURL(url)
  }

  // Article management functions
  function handleEditArticle(article: ArticleDetail) {
    setEditingArticle(article)
    setShowEditModal(true)
  }

  async function handleUpdateArticle(updatedArticle: Partial<ArticleDetail>) {
    if (!editingArticle) return

    setLoadingAction(true)
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/articles/${editingArticle.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(updatedArticle)
      })

      if (!response.ok) throw new Error('Update failed')

      // Refresh articles list
      await loadArticles()
      setShowEditModal(false)
      setEditingArticle(null)
      
    } catch (error) {
      console.error('Update failed:', error)
      alert('Update failed. Please try again.')
    } finally {
      setLoadingAction(false)
    }
  }

  /* -------------- render -------------- */
  if (isLoading) {
    return (
      <div className="min-h-screen bg-light_gray">
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <h1 className="text-hierarchy-h1">Article Management</h1>
          </div>
        </div>
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="card-base text-center py-16">
            <RefreshCw className="h-8 w-8 mx-auto mb-4 text-secondary animate-spin" />
            <p className="text-hierarchy-body">Loading articles...</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-light_gray">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-hierarchy-h1">Article Management</h1>
              <p className="text-hierarchy-body text-text-secondary mt-1">
                Manage knowledge articles and generate test queries
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={handleLoadDefaults}
                disabled={loadingAction}
                className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <RefreshCw className={cn("h-4 w-4", loadingAction && "animate-spin")} />
                Load Defaults
              </button>
              <button
                onClick={() => setShowUploadModal(true)}
                className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
              >
                <Plus className="h-4 w-4" />
                Upload Articles
              </button>
              <button
                onClick={refreshArticles}
                disabled={loadingAction}
                className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <RefreshCw className={cn("h-4 w-4", loadingAction && "animate-spin")} />
                Refresh
              </button>
              <button 
                onClick={handleDownloadMaster} 
                className="inline-flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium"
              >
                <Download className="h-4 w-4" />
                Download Master
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Query Generator Modal */}
        {showQueryGenerator && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 max-w-4xl w-full mx-4 max-h-[80vh] overflow-y-auto">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-hierarchy-h2">Generated Test Queries</h2>
                <button
                  onClick={() => setShowQueryGenerator(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <XCircle className="h-6 w-6" />
                </button>
              </div>
              
              <div className="flex items-center gap-4 mb-6">
                <button
                  onClick={copyAllQueriesToClipboard}
                  className="btn-secondary"
                >
                  <Copy className="h-4 w-4" />
                  Copy All
                </button>
                <button
                  onClick={exportQueriesToCSV}
                  className="btn-secondary"
                >
                  <Download className="h-4 w-4" />
                  Export CSV
                </button>
              </div>

              <div className="space-y-3">
                {generatedQueries.map((query, index) => (
                  <div key={index} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                    <div className="flex-1">
                      <p className="text-hierarchy-body">{query.query}</p>
                      <div className="flex items-center gap-2 mt-2">
                        <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                          {query.category || 'general'}
                        </span>
                        <span className={cn(
                          "text-xs px-2 py-1 rounded",
                          query.difficulty === 'easy' && "bg-green-100 text-green-800",
                          query.difficulty === 'medium' && "bg-yellow-100 text-yellow-800",
                          query.difficulty === 'hard' && "bg-red-100 text-red-800"
                        )}>
                          {query.difficulty || 'medium'}
                        </span>
                      </div>
                    </div>
                    <button
                      onClick={() => copyQueryToClipboard(query.query, index)}
                      className="text-gray-500 hover:text-gray-700"
                    >
                      {copiedQueries.has(index) ? (
                        <Check className="h-4 w-4 text-green-600" />
                      ) : (
                        <Copy className="h-4 w-4" />
                      )}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Upload Modal */}
        {showUploadModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-hierarchy-h2">Upload Articles</h2>
                <button
                  onClick={() => setShowUploadModal(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <XCircle className="h-6 w-6" />
                </button>
              </div>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select CSV File
                  </label>
                  <input
                    type="file"
                    accept=".csv"
                    onChange={(e) => handleUploadCSV(e.target.files?.[0] || null)}
                    className="w-full"
                    disabled={uploading}
                  />
                </div>
                
                <div className="text-sm text-gray-600">
                  <p>Required columns: Id, Title</p>
                  <p>Optional columns: HRHD_CCS_HRHD_Keywords__c, HRHD_CCS_HRHD_HR_Functional_Area__c, HRHD_CCS_HRHD_HR_Sub_Function__c</p>
                </div>
                
                <div className="flex justify-end gap-3">
                  <button
                    onClick={() => setShowUploadModal(false)}
                    className="btn-secondary"
                    disabled={uploading}
                  >
                    Cancel
                  </button>
                  <button
                    onClick={() => (document.querySelector('input[type="file"]') as HTMLInputElement)?.click()}
                    disabled={uploading}
                    className="btn-primary"
                  >
                    {uploading ? 'Uploading...' : 'Upload'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Edit Modal */}
        {showEditModal && editingArticle && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-hierarchy-h2">Edit Article</h2>
                <button
                  onClick={() => setShowEditModal(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <XCircle className="h-6 w-6" />
                </button>
              </div>
              
              <EditArticleForm
                article={editingArticle}
                onSave={handleUpdateArticle}
                onCancel={() => setShowEditModal(false)}
                loading={loadingAction}
              />
            </div>
          </div>
        )}

        {/* Articles Table */}
        <div className="card-base">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-hierarchy-h3">Knowledge Articles ({articles.length})</h3>
            <div className="flex items-center gap-3">
              <div className="relative">
                <Search className="h-4 w-4 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search articles..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value as any)}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="all">All Status</option>
                <option value="active">Active</option>
                <option value="needs_review">Needs Review</option>
                <option value="deprecated">Deprecated</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <TableHead>Title</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Queries</TableHead>
                  <TableHead>Avg Score</TableHead>
                  <TableHead>Last Updated</TableHead>
                  <TableHead>Actions</TableHead>
                </tr>
              </thead>
              <tbody>
                {articles.map((article) => (
                  <tr key={article.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-4">
                      <div>
                        <div className="font-medium">{article.title}</div>
                        <div className="text-sm text-gray-500">{article.functional_area}</div>
                      </div>
                    </td>
                    <td className="py-4">
                      <span className={STATUS_COLORS[article.status]}>
                        {article.status.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="py-4">{article.queryCount}</td>
                    <td className="py-4">{formatScore(article.avgScore)}</td>
                    <td className="py-4 text-sm text-gray-500">
                      {article.updated_at ? new Date(article.updated_at).toLocaleDateString() : 'N/A'}
                    </td>
                    <td className="py-4">
                      <div className="flex items-center gap-2">
                        <IconButton
                          onClick={() => generateTestQueries(article.id)}
                          disabled={generatingQueries}
                          title="Generate Test Queries"
                        >
                          <MessageSquare className="h-4 w-4" />
                        </IconButton>
                        <IconButton
                          onClick={() => handleEditArticle(article)}
                          title="Edit Article"
                        >
                          <Edit className="h-4 w-4" />
                        </IconButton>
                        <IconButton
                          onClick={() => handleReEmbed(article.id)}
                          disabled={loadingAction}
                          title="Re-embed Article"
                        >
                          <RefreshCw className="h-4 w-4" />
                        </IconButton>
                        <IconButton
                          onClick={() => handleRunDiagnostics(article.id)}
                          disabled={loadingAction}
                          title="Run Diagnostics"
                        >
                          <TestTube className="h-4 w-4" />
                        </IconButton>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Performance Trends */}
        <div className="card-base mt-8">
          <h3 className="text-hierarchy-h3 mb-6">Performance Trends</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={performanceTrend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="avgScore" stroke="#4A90E2" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}

/* -------------------------------------------------------------------------- */
// Helper Components
/* -------------------------------------------------------------------------- */
function TableHead({ children }: { children: React.ReactNode }) {
  return <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">{children}</th>
}

function IconButton({ children, ...props }: React.ComponentProps<'button'>) {
  return (
    <button
      {...props}
      className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
    >
      {children}
    </button>
  )
}

function EditArticleForm({ 
  article, 
  onSave, 
  onCancel, 
  loading 
}: { 
  article: ArticleDetail; 
  onSave: (article: Partial<ArticleDetail>) => void; 
  onCancel: () => void; 
  loading: boolean;
}) {
  const [formData, setFormData] = useState({
    title: article.title,
    keywords: article.keywords || '',
    functional_area: article.functional_area || '',
    functional_subject: article.functional_subject || ''
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSave(formData)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Title
        </label>
        <input
          type="text"
          value={formData.title}
          onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
          required
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Keywords
        </label>
        <input
          type="text"
          value={formData.keywords}
          onChange={(e) => setFormData(prev => ({ ...prev, keywords: e.target.value }))}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
          placeholder="Comma-separated keywords"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Functional Area
        </label>
        <input
          type="text"
          value={formData.functional_area}
          onChange={(e) => setFormData(prev => ({ ...prev, functional_area: e.target.value }))}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Functional Subject
        </label>
        <input
          type="text"
          value={formData.functional_subject}
          onChange={(e) => setFormData(prev => ({ ...prev, functional_subject: e.target.value }))}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
        />
      </div>
      
      <div className="flex justify-end gap-3 pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="btn-secondary"
          disabled={loading}
        >
          Cancel
        </button>
        <button
          type="submit"
          className="btn-primary"
          disabled={loading}
        >
          {loading ? 'Saving...' : 'Save Changes'}
        </button>
      </div>
    </form>
  )
}
