/**
 * Articles Management Page
 * Comprehensive article insights and management tools with real data
 */

'use client'

import { useState, useEffect } from 'react'
import { 
  Search, 
  Filter, 
  TestTube, 
  RefreshCw, 
  Download,
  Settings,
  TrendingUp,
  TrendingDown,
  Minus,
  Eye,
  Edit3,
  AlertTriangle,
  CheckCircle,
  XCircle
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell
} from 'recharts'

import { QueryAnalysisResult } from '@/types'
import { 
  parseCSVData, 
  getArticlePerformance, 
  SAMPLE_CSV_DATA
} from '@/lib/data'
import { formatPercentage, formatScore, cn } from '@/lib/utils'

// Mock article data based on CSV analysis
interface ArticleDetail {
  id: string
  title: string
  content: string
  lastUpdated: string
  status: 'active' | 'needs_review' | 'deprecated'
  queryCount: number
  avgScore: number
  resolvedRate: number
  segmentTypes: string[]
  category: string
  tags: string[]
}

const MOCK_ARTICLES: ArticleDetail[] = [
  {
    id: 'ka03j000000F6dDAAS',
    title: 'Leave Accrual Audit Process',
    content: 'The Leave Accrual Audit is a process that ensures accurate tracking and adjustment of leave accruals for employees...',
    lastUpdated: '2024-01-15',
    status: 'active',
    queryCount: 45,
    avgScore: 0.582,
    resolvedRate: 88.9,
    segmentTypes: ['title', 'body'],
    category: 'HR Policies',
    tags: ['leave', 'audit', 'accrual', 'vacation']
  },
  {
    id: 'ka03j000000F6dDBBB',
    title: 'Vacation Request Guidelines',
    content: 'To request vacation time you need to submit a request through the employee portal...',
    lastUpdated: '2024-01-10',
    status: 'active',
    queryCount: 67,
    avgScore: 0.742,
    resolvedRate: 95.5,
    segmentTypes: ['title', 'body'],
    category: 'HR Policies',
    tags: ['vacation', 'request', 'portal', 'time-off']
  },
  {
    id: 'ka03j000000F6dDCCC',
    title: 'Employee Benefits Overview',
    content: 'We offer comprehensive benefits including health insurance and retirement plans...',
    lastUpdated: '2023-12-01',
    status: 'needs_review',
    queryCount: 23,
    avgScore: 0.423,
    resolvedRate: 52.2,
    segmentTypes: ['body'],
    category: 'Benefits',
    tags: ['benefits', 'insurance', 'retirement', 'health']
  }
]

const STATUS_COLORS = {
  active: 'bg-green-100 text-green-800',
  needs_review: 'bg-yellow-100 text-yellow-800',
  deprecated: 'bg-red-100 text-red-800'
}

const STATUS_ICONS = {
  active: CheckCircle,
  needs_review: AlertTriangle,
  deprecated: XCircle
}

export default function ArticlesPage() {
  const [articles, setArticles] = useState<ArticleDetail[]>(MOCK_ARTICLES)
  const [analyticsData, setAnalyticsData] = useState<QueryAnalysisResult[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [selectedArticle, setSelectedArticle] = useState<ArticleDetail | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  // Load analytics data for article performance
  useEffect(() => {
    const data = parseCSVData(SAMPLE_CSV_DATA)
    setAnalyticsData(data)
  }, [])

  // Filter articles based on search and filters
  const filteredArticles = articles.filter(article => {
    const matchesSearch = article.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         article.content.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         article.tags.some(tag => tag.toLowerCase().includes(searchTerm.toLowerCase()))
    
    const matchesStatus = statusFilter === 'all' || article.status === statusFilter
    const matchesCategory = categoryFilter === 'all' || article.category === categoryFilter
    
    return matchesSearch && matchesStatus && matchesCategory
  })

  const articlePerformance = getArticlePerformance(analyticsData)

  // Get performance trend (mock data)
  const performanceTrend = [
    { month: 'Jan', avgScore: 0.72, queryCount: 145 },
    { month: 'Feb', avgScore: 0.75, queryCount: 167 },
    { month: 'Mar', avgScore: 0.68, queryCount: 189 },
    { month: 'Apr', avgScore: 0.81, queryCount: 203 },
    { month: 'May', avgScore: 0.77, queryCount: 221 },
    { month: 'Jun', avgScore: 0.83, queryCount: 234 }
  ]

  const handleReEmbed = async (articleId: string) => {
    setIsLoading(true)
    // Mock re-embedding process
    await new Promise(resolve => setTimeout(resolve, 2000))
    setIsLoading(false)
    // Update article status or show success message
  }

  const handleRunDiagnostics = async (articleId: string) => {
    setIsLoading(true)
    // Mock diagnostics process
    await new Promise(resolve => setTimeout(resolve, 1500))
    setIsLoading(false)
    // Show diagnostics results
  }

  return (
    <div className="min-h-screen bg-light_gray">
      {/* Page Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <h1 className="text-hierarchy-h1">Article Insights</h1>
            <div className="flex items-center gap-4">
              <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-light_gray transition-colors">
                <Download className="h-4 w-4" />
                Export Report
              </button>
              <button className="flex items-center gap-2 px-4 py-2 bg-secondary text-white rounded-lg hover:bg-primary transition-colors">
                <TestTube className="h-4 w-4" />
                Run Bulk Diagnostics
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Performance Overview */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
          {/* Performance Summary Cards */}
          <div className="lg:col-span-1 space-y-6">
            <div className="card-base">
              <h3 className="text-hierarchy-h3 mb-4">Performance Summary</h3>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-hierarchy-caption">Total Articles</span>
                  <span className="text-2xl font-bold text-primary">{articles.length}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-hierarchy-caption">Avg Performance</span>
                  <span className="text-2xl font-bold text-primary">
                    {formatScore(articles.reduce((sum, a) => sum + a.avgScore, 0) / articles.length)}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-hierarchy-caption">Need Review</span>
                  <span className="text-2xl font-bold text-yellow-600">
                    {articles.filter(a => a.status === 'needs_review').length}
                  </span>
                </div>
              </div>
            </div>

            <div className="card-base">
              <h3 className="text-hierarchy-h3 mb-4">Status Distribution</h3>
              <div className="space-y-3">
                {Object.entries(
                  articles.reduce((acc, article) => {
                    acc[article.status] = (acc[article.status] || 0) + 1
                    return acc
                  }, {} as Record<string, number>)
                ).map(([status, count]) => {
                  const Icon = STATUS_ICONS[status as keyof typeof STATUS_ICONS]
                  return (
                    <div key={status} className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Icon className="h-4 w-4" />
                        <span className="capitalize">{status.replace('_', ' ')}</span>
                      </div>
                      <span className="font-medium">{count}</span>
                    </div>
                  )
                })}
              </div>
            </div>
          </div>

          {/* Performance Trend Chart */}
          <div className="lg:col-span-2">
            <div className="card-base">
              <h3 className="text-hierarchy-h3 mb-4">Performance Trend</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={performanceTrend}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis yAxisId="left" domain={[0, 1]} />
                  <YAxis yAxisId="right" orientation="right" />
                  <Tooltip />
                  <Line 
                    yAxisId="left"
                    type="monotone" 
                    dataKey="avgScore" 
                    stroke="#4A90E2" 
                    strokeWidth={2}
                    name="Avg Score"
                  />
                  <Bar 
                    yAxisId="right"
                    dataKey="queryCount" 
                    fill="#0D1B3D"
                    fillOpacity={0.3}
                    name="Query Count"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Search and Filters */}
        <div className="card-base mb-8">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="h-5 w-5 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search articles by title, content, or tags..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary focus:border-transparent"
                />
              </div>
            </div>
            
            <div className="flex gap-4">
              <select 
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary"
              >
                <option value="all">All Status</option>
                <option value="active">Active</option>
                <option value="needs_review">Needs Review</option>
                <option value="deprecated">Deprecated</option>
              </select>
              
              <select 
                value={categoryFilter}
                onChange={(e) => setCategoryFilter(e.target.value)}
                className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary"
              >
                <option value="all">All Categories</option>
                <option value="HR Policies">HR Policies</option>
                <option value="Benefits">Benefits</option>
                <option value="IT Support">IT Support</option>
              </select>
            </div>
          </div>
        </div>

        {/* Articles Table */}
        <div className="card-base">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-hierarchy-h3">
              Articles ({filteredArticles.length} of {articles.length})
            </h3>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Article</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Status</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Performance</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Query Count</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Resolution Rate</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Last Updated</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredArticles.map((article) => {
                  const StatusIcon = STATUS_ICONS[article.status]
                  const trendIcon = article.avgScore > 0.7 ? TrendingUp : article.avgScore > 0.5 ? Minus : TrendingDown
                  const trendColor = article.avgScore > 0.7 ? 'text-green-500' : article.avgScore > 0.5 ? 'text-yellow-500' : 'text-red-500'
                  const TrendIcon = trendIcon
                  
                  return (
                    <tr key={article.id} className="border-b border-gray-100 hover:bg-light_gray">
                      <td className="py-4 px-4">
                        <div>
                          <div className="font-medium text-primary">{article.title}</div>
                          <div className="text-hierarchy-caption text-text-secondary">
                            {article.category} • {article.id}
                          </div>
                          <div className="flex gap-1 mt-1">
                            {article.tags.slice(0, 3).map(tag => (
                              <span key={tag} className="px-2 py-1 bg-light_gray text-xs rounded">
                                {tag}
                              </span>
                            ))}
                          </div>
                        </div>
                      </td>
                      
                      <td className="py-4 px-4">
                        <span className={cn("px-2 py-1 rounded-full text-xs font-medium", STATUS_COLORS[article.status])}>
                          <StatusIcon className="h-3 w-3 inline mr-1" />
                          {article.status.replace('_', ' ')}
                        </span>
                      </td>
                      
                      <td className="py-4 px-4">
                        <div className="flex items-center gap-2">
                          <TrendIcon className={cn("h-4 w-4", trendColor)} />
                          <span className="font-medium">{formatScore(article.avgScore)}</span>
                          <div className="w-12 bg-gray-200 rounded-full h-2">
                            <div 
                              className="bg-secondary h-2 rounded-full" 
                              style={{ width: `${Math.min(article.avgScore * 100, 100)}%` }}
                            ></div>
                          </div>
                        </div>
                      </td>
                      
                      <td className="py-4 px-4">{article.queryCount}</td>
                      
                      <td className="py-4 px-4">{formatPercentage(article.resolvedRate / 100)}</td>
                      
                      <td className="py-4 px-4 text-hierarchy-caption">
                        {new Date(article.lastUpdated).toLocaleDateString()}
                      </td>
                      
                      <td className="py-4 px-4">
                        <div className="flex gap-2">
                          <button 
                            onClick={() => setSelectedArticle(article)}
                            className="p-2 text-secondary hover:bg-light_gray rounded-lg transition-colors"
                            title="View Details"
                          >
                            <Eye className="h-4 w-4" />
                          </button>
                          <button 
                            onClick={() => handleRunDiagnostics(article.id)}
                            disabled={isLoading}
                            className="p-2 text-secondary hover:bg-light_gray rounded-lg transition-colors disabled:opacity-50"
                            title="Run Diagnostics"
                          >
                            <TestTube className="h-4 w-4" />
                          </button>
                          <button 
                            onClick={() => handleReEmbed(article.id)}
                            disabled={isLoading}
                            className="p-2 text-secondary hover:bg-light_gray rounded-lg transition-colors disabled:opacity-50"
                            title="Re-embed Article"
                          >
                            <RefreshCw className={cn("h-4 w-4", isLoading && "animate-spin")} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Article Detail Modal */}
        {selectedArticle && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <h2 className="text-hierarchy-h2">{selectedArticle.title}</h2>
                  <button 
                    onClick={() => setSelectedArticle(null)}
                    className="text-gray-500 hover:text-gray-700"
                  >
                    <XCircle className="h-6 w-6" />
                  </button>
                </div>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  <div>
                    <h4 className="font-medium mb-2">Performance Metrics</h4>
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span>Avg Score:</span>
                        <span className="font-medium">{formatScore(selectedArticle.avgScore)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Query Count:</span>
                        <span className="font-medium">{selectedArticle.queryCount}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Resolution Rate:</span>
                        <span className="font-medium">{formatPercentage(selectedArticle.resolvedRate / 100)}</span>
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <h4 className="font-medium mb-2">Article Details</h4>
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span>Category:</span>
                        <span className="font-medium">{selectedArticle.category}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Status:</span>
                        <span className={cn("px-2 py-1 rounded text-xs", STATUS_COLORS[selectedArticle.status])}>
                          {selectedArticle.status.replace('_', ' ')}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Last Updated:</span>
                        <span className="font-medium">{new Date(selectedArticle.lastUpdated).toLocaleDateString()}</span>
                      </div>
                    </div>
                  </div>
                </div>
                
                <div className="mb-6">
                  <h4 className="font-medium mb-2">Content Preview</h4>
                  <p className="text-gray-700 bg-light_gray p-4 rounded-lg">
                    {selectedArticle.content}
                  </p>
                </div>
                
                <div className="mb-6">
                  <h4 className="font-medium mb-2">Tags</h4>
                  <div className="flex flex-wrap gap-2">
                    {selectedArticle.tags.map(tag => (
                      <span key={tag} className="px-3 py-1 bg-secondary text-white text-sm rounded-full">
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
                
                <div className="flex gap-4">
                  <button 
                    onClick={() => handleRunDiagnostics(selectedArticle.id)}
                    className="flex items-center gap-2 px-4 py-2 bg-secondary text-white rounded-lg hover:bg-primary transition-colors"
                  >
                    <TestTube className="h-4 w-4" />
                    Run Diagnostics
                  </button>
                  <button 
                    onClick={() => handleReEmbed(selectedArticle.id)}
                    className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-light_gray transition-colors"
                  >
                    <RefreshCw className="h-4 w-4" />
                    Re-embed
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
} 