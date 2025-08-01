/**
 * Enhanced Analytics Dashboard Page
 * Comprehensive HR analytics with advanced insights and visualizations
 */

'use client'

import { useState, useEffect } from 'react'
import { 
  TrendingUp, 
  Target, 
  CheckCircle, 
  AlertCircle,
  Download,
  Filter,
  RefreshCw,
  BarChart3,
  PieChart,
  Activity,
  Users,
  Clock,
  BookOpen,
  Lightbulb,
  ArrowUpRight,
  ArrowDownRight,
  Minus
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart as RechartsPieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Area,
  AreaChart,
  ComposedChart
} from 'recharts'

import { formatPercentage, formatScore, cn } from '@/lib/utils'

const COLORS = {
  primary: '#4a90e2',
  secondary: '#1f3a5f',
  success: '#28a745',
  warning: '#ffc107',
  danger: '#dc3545',
  light: '#f8f9fa',
  purple: '#8B5CF6',
  teal: '#14B8A6'
}

interface DashboardData {
  kpis: {
    total_queries: number
    avg_top_score: number
    avg_answer_score: number
    resolved_percentage: number
    avg_processing_time_ms: number
    total_tokens_used: number
    threshold_met_percentage: number
    answer_provided_percentage: number
    period_comparison: {
      queries_change: number
      score_change: number
      resolution_change: number
    }
  }
  insights: Array<{
    type: 'success' | 'warning' | 'info'
    title: string
    message: string
    priority: 'high' | 'medium' | 'low'
    action: string
  }>
  trends: {
    daily_trends: Array<any>
    hourly_patterns: Array<any>
    time_filter: string
  }
}

interface CategoryAnalysis {
  category_analysis: Array<{
    category: string
    avg_top_score: number
    query_count: number
    avg_answer_score: number
    resolved_count: number
    avg_processing_time: number
    resolution_rate: number
  }>
  subcategory_analysis: Array<any>
  error_patterns: {
    diagnosis_distribution: Record<string, number>
    errors_by_category: Record<string, number>
    common_errors: Record<string, number>
  }
}

interface AgentPerformance {
  agent_performance: Array<{
    agent_id: string
    avg_top_score: number
    query_count: number
    avg_answer_score: number
    resolved_count: number
    avg_processing_time: number
    avg_conversation_length: number
    resolution_rate: number
    efficiency_score: number
  }>
  workload_distribution: {
    workload_distribution: Record<string, number>
    total_agents: number
    avg_queries_per_agent: number
    workload_balance_score: number
  }
  performance_trends: Array<any>
}

interface TemporalAnalysis {
  hourly_patterns: Array<{
    hour: number
    avg_score: number
    query_count: number
  }>
  daily_patterns: Array<{
    day_of_week: string
    avg_top_score: number
    avg_answer_score: number
    resolved_count: number
    query_count: number
    resolution_rate: number
  }>
  weekly_trends: Array<any>
}

interface Recommendations {
  recommendations: Array<{
    type: string
    priority: 'high' | 'medium' | 'low'
    title: string
    description: string
    action: string
    impact: string
  }>
  priority: string
}

interface ArticlePerformance {
  article_performance: Array<{
    article_id: string
    query_count: number
    avg_score: number
    resolution_rate: number
    impact_score: number
  }>
  top_articles: Array<{
    article_id: string
    query_count: number
    avg_score: number
    resolution_rate: number
    impact_score: number
  }>
  article_impact: Array<{
    category: string
    count: number
    avg_resolution_rate: number
  }>
}

interface QueryQuality {
  quality_distribution: Array<{
    quality: string
    count: number
    percentage: number
  }>
  diagnosis_breakdown: Array<{
    diagnosis: string
    count: number
    percentage: number
  }>
  score_trends: Array<{
    range: string
    count: number
    percentage: number
  }>
}

export default function EnhancedAnalyticsPage() {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [categoryData, setCategoryData] = useState<CategoryAnalysis | null>(null)
  const [agentData, setAgentData] = useState<AgentPerformance | null>(null)
  const [temporalData, setTemporalData] = useState<TemporalAnalysis | null>(null)
  const [recommendations, setRecommendations] = useState<Recommendations | null>(null)
  const [articleData, setArticleData] = useState<ArticlePerformance | null>(null)
  const [qualityData, setQualityData] = useState<QueryQuality | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [timeFilter, setTimeFilter] = useState('30d')
  const [activeTab, setActiveTab] = useState('overview')

  // Load data on component mount
  useEffect(() => {
    loadEnhancedAnalyticsData()
  }, [timeFilter])

  const loadEnhancedAnalyticsData = async () => {
    setIsLoading(true)
    setError(null)
    
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      
      // Load all data in parallel
      const [overviewRes, categoryRes, agentRes, temporalRes, recommendationsRes, articleRes, qualityRes] = await Promise.all([
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/dashboard/overview?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/charts/category-analysis?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/charts/agent-performance?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/charts/temporal-analysis?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/insights/recommendations?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/charts/article-performance?time_filter=${timeFilter}`),
        fetch(`${API_BASE_URL}/api/v1/analysis/enhanced/charts/query-quality?time_filter=${timeFilter}`)
      ])

      // Check responses and set data
      if (overviewRes.ok) {
        const overviewData = await overviewRes.json()
        setDashboardData(overviewData.data)
      }

      if (categoryRes.ok) {
        const categoryData = await categoryRes.json()
        setCategoryData(categoryData.data)
      }

      if (agentRes.ok) {
        const agentData = await agentRes.json()
        setAgentData(agentData.data)
      }

      if (temporalRes.ok) {
        const temporalData = await temporalRes.json()
        setTemporalData(temporalData.data)
      }

      if (recommendationsRes.ok) {
        const recommendationsData = await recommendationsRes.json()
        setRecommendations(recommendationsData.data)
      }

      if (articleRes.ok) {
        const articleData = await articleRes.json()
        setArticleData(articleData.data)
      }

      if (qualityRes.ok) {
        const qualityData = await qualityRes.json()
        setQualityData(qualityData.data)
      }
      
    } catch (error) {
      console.error('Failed to load enhanced analytics data:', error)
      setError('Failed to load analytics data. Please try again.')
      
      // Set fallback data
      setDashboardData({
        kpis: {
          total_queries: 15420,
          avg_top_score: 0.87,
          avg_answer_score: 0.82,
          resolved_percentage: 78.5,
          avg_processing_time_ms: 1250,
          total_tokens_used: 2847500,
          threshold_met_percentage: 85.2,
          answer_provided_percentage: 92.1,
          period_comparison: {
            queries_change: 12.5,
            score_change: 3.2,
            resolution_change: 5.8
          }
        },
        insights: [
          {
            type: 'success',
            title: 'Performance Improving',
            message: 'Recent scores improved by 3.2%',
            priority: 'medium',
            action: 'Continue current training programs'
          }
        ],
        trends: {
          daily_trends: [],
          hourly_patterns: [],
          time_filter: timeFilter
        }
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleExport = async () => {
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_BASE_URL}/api/v1/analysis/export`)
      if (!response.ok) throw new Error('Export failed')
      
      const result = await response.json()
      
      // Create and download CSV file
      const blob = new Blob([result.data.csv_content], { type: 'text/csv' })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = result.data.filename
      a.click()
      window.URL.revokeObjectURL(url)
      
    } catch (error) {
      console.error('Export failed:', error)
      alert('Export failed. Please try again.')
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-light_gray">
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <h1 className="text-hierarchy-h1">Enhanced Analytics Dashboard</h1>
          </div>
        </div>
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="card-base text-center py-16">
            <RefreshCw className="h-8 w-8 mx-auto mb-4 text-secondary animate-spin" />
            <p className="text-hierarchy-body">Loading enhanced analytics data...</p>
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-light_gray">
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <h1 className="text-hierarchy-h1">Enhanced Analytics Dashboard</h1>
          </div>
        </div>
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="card-base text-center py-16">
            <AlertCircle className="h-8 w-8 mx-auto mb-4 text-error" />
            <p className="text-hierarchy-body text-error mb-4">{error}</p>
            <button onClick={loadEnhancedAnalyticsData} className="btn-primary">
              <RefreshCw className="h-4 w-4 mr-2" />
              Retry
            </button>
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
              <h1 className="text-hierarchy-h1">Enhanced Analytics Dashboard</h1>
              <p className="text-hierarchy-body text-text-secondary mt-1">
                Comprehensive HR performance insights and actionable recommendations
              </p>
            </div>
            <div className="flex items-center gap-3">
              <select
                value={timeFilter}
                onChange={(e) => setTimeFilter(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="7d">Last 7 days</option>
                <option value="30d">Last 30 days</option>
                <option value="90d">Last 90 days</option>
                <option value="all">All time</option>
              </select>
              <button onClick={handleExport} className="btn-secondary">
                <Download className="h-4 w-4" />
                Export Data
              </button>
              <button onClick={loadEnhancedAnalyticsData} className="btn-secondary">
                <RefreshCw className="h-4 w-4" />
                Refresh
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6">
          <nav className="flex space-x-8">
            {[
              { id: 'overview', label: 'Overview', icon: Activity },
              { id: 'categories', label: 'Categories', icon: BarChart3 },
              { id: 'agents', label: 'Agents', icon: Users },
              { id: 'temporal', label: 'Temporal', icon: Clock },
              { id: 'articles', label: 'Articles', icon: BookOpen },
              { id: 'quality', label: 'Quality', icon: Target },
              { id: 'recommendations', label: 'Recommendations', icon: Lightbulb }
            ].map((tab) => {
              const Icon = tab.icon
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={cn(
                    "flex items-center gap-2 py-4 px-1 border-b-2 font-medium text-sm",
                    activeTab === tab.id
                      ? "border-primary text-primary"
                      : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {tab.label}
                </button>
              )
            })}
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {activeTab === 'overview' && <OverviewTab dashboardData={dashboardData} />}
        {activeTab === 'categories' && <CategoriesTab categoryData={categoryData} />}
        {activeTab === 'agents' && <AgentsTab agentData={agentData} />}
        {activeTab === 'temporal' && <TemporalTab temporalData={temporalData} />}
        {activeTab === 'articles' && <ArticlesTab articleData={articleData} />}
        {activeTab === 'quality' && <QualityTab qualityData={qualityData} />}
        {activeTab === 'recommendations' && <RecommendationsTab recommendations={recommendations} />}
      </div>
    </div>
  )
}

// Overview Tab Component
function OverviewTab({ dashboardData }: { dashboardData: DashboardData | null }) {
  if (!dashboardData) return null

  const { kpis, insights, trends } = dashboardData

  return (
    <>
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <EnhancedMetricCard
          title="Total Queries"
          value={kpis.total_queries.toLocaleString()}
          delta={kpis.period_comparison?.queries_change}
          icon={<Activity className="h-5 w-5" />}
          color="primary"
        />
        <EnhancedMetricCard
          title="Avg Top Score"
          value={formatScore(kpis.avg_top_score)}
          delta={kpis.period_comparison?.score_change}
          icon={<Target className="h-5 w-5" />}
          color="secondary"
        />
        <EnhancedMetricCard
          title="Resolution Rate"
          value={formatPercentage(kpis.resolved_percentage)}
          delta={kpis.period_comparison?.resolution_change}
          icon={<CheckCircle className="h-5 w-5" />}
          color="success"
        />
        <EnhancedMetricCard
          title="Processing Time"
          value={`${kpis.avg_processing_time_ms}ms`}
          icon={<Clock className="h-5 w-5" />}
          color="warning"
        />
      </div>

      {/* Insights */}
      {insights && insights.length > 0 && (
        <div className="mb-8">
          <h3 className="text-hierarchy-h3 mb-4">Key Insights</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {insights.map((insight, index) => (
              <div
                key={index}
                className={cn(
                  "p-4 rounded-lg border-l-4",
                  insight.type === 'success' && "bg-green-50 border-green-400",
                  insight.type === 'warning' && "bg-yellow-50 border-yellow-400",
                  insight.type === 'info' && "bg-blue-50 border-blue-400"
                )}
              >
                <div className="flex items-start">
                  {insight.type === 'success' && <CheckCircle className="h-5 w-5 text-green-600 mt-0.5 mr-3" />}
                  {insight.type === 'warning' && <AlertCircle className="h-5 w-5 text-yellow-600 mt-0.5 mr-3" />}
                  {insight.type === 'info' && <Lightbulb className="h-5 w-5 text-blue-600 mt-0.5 mr-3" />}
                  <div>
                    <h4 className="font-medium text-gray-900">{insight.title}</h4>
                    <p className="text-sm text-gray-600 mt-1">{insight.message}</p>
                    <p className="text-xs text-gray-500 mt-2">Action: {insight.action}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Trends */}
      {trends && trends.hourly_patterns && trends.hourly_patterns.length > 0 && (
        <div className="card-base mb-8">
          <h3 className="text-hierarchy-h3 mb-6">Hourly Performance Patterns</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={trends.hourly_patterns}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="hour" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Bar yAxisId="left" dataKey="query_count" fill={COLORS.primary} opacity={0.8} />
                <Line yAxisId="right" type="monotone" dataKey="avg_score" stroke={COLORS.secondary} strokeWidth={2} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </>
  )
}

// Categories Tab Component
function CategoriesTab({ categoryData }: { categoryData: CategoryAnalysis | null }) {
  if (!categoryData) return null

  const { category_analysis, error_patterns } = categoryData

  return (
    <>
      {/* Category Performance */}
      <div className="card-base mb-8">
        <h3 className="text-hierarchy-h3 mb-6">Category Performance Analysis</h3>
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={category_analysis}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="category" angle={-45} textAnchor="end" height={80} />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Bar yAxisId="left" dataKey="query_count" fill={COLORS.primary} name="Query Count" />
              <Line yAxisId="right" type="monotone" dataKey="avg_top_score" stroke={COLORS.secondary} strokeWidth={2} name="Avg Score" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Error Patterns */}
      {error_patterns && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-6">Diagnosis Distribution</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <RechartsPieChart>
                  <Pie
                    data={Object.entries(error_patterns.diagnosis_distribution).map(([key, value]) => ({
                      name: key,
                      value: value
                    }))}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {Object.entries(error_patterns.diagnosis_distribution).map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={Object.values(COLORS)[index % Object.keys(COLORS).length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </RechartsPieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-6">Errors by Category</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={Object.entries(error_patterns.errors_by_category).map(([key, value]) => ({
                  category: key,
                  errors: value
                }))}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="category" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="errors" fill={COLORS.danger} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

// Agents Tab Component
function AgentsTab({ agentData }: { agentData: AgentPerformance | null }) {
  if (!agentData) return null

  const { agent_performance, workload_distribution } = agentData

  return (
    <>
      {/* Agent Performance */}
      <div className="card-base mb-8">
        <h3 className="text-hierarchy-h3 mb-6">Agent Performance Analysis</h3>
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={agent_performance}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="agent_id" angle={-45} textAnchor="end" height={80} />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Bar yAxisId="left" dataKey="query_count" fill={COLORS.primary} name="Query Count" />
              <Line yAxisId="right" type="monotone" dataKey="efficiency_score" stroke={COLORS.success} strokeWidth={2} name="Efficiency Score" />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Workload Distribution */}
      {workload_distribution && (
        <div className="card-base">
          <h3 className="text-hierarchy-h3 mb-6">Workload Distribution</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            <div className="text-center">
              <div className="text-2xl font-bold text-primary">{workload_distribution.total_agents}</div>
              <div className="text-sm text-gray-600">Total Agents</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-secondary">{workload_distribution.avg_queries_per_agent.toFixed(0)}</div>
              <div className="text-sm text-gray-600">Avg Queries per Agent</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-success">{(workload_distribution.workload_balance_score * 100).toFixed(1)}%</div>
              <div className="text-sm text-gray-600">Workload Balance</div>
            </div>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={Object.entries(workload_distribution.workload_distribution).map(([key, value]) => ({
                agent: key,
                queries: value
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="agent" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="queries" fill={COLORS.teal} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </>
  )
}

// Temporal Tab Component
function TemporalTab({ temporalData }: { temporalData: TemporalAnalysis | null }) {
  if (!temporalData) return null

  const { hourly_patterns, daily_patterns } = temporalData

  return (
    <>
      {/* Hourly Patterns */}
      {hourly_patterns && hourly_patterns.length > 0 && (
        <div className="card-base mb-8">
          <h3 className="text-hierarchy-h3 mb-6">Hourly Performance Patterns</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={hourly_patterns}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="hour" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Bar yAxisId="left" dataKey="query_count" fill={COLORS.primary} opacity={0.8} />
                <Line yAxisId="right" type="monotone" dataKey="avg_score" stroke={COLORS.secondary} strokeWidth={2} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Daily Patterns */}
      {daily_patterns && daily_patterns.length > 0 && (
        <div className="card-base">
          <h3 className="text-hierarchy-h3 mb-6">Daily Performance Patterns</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={daily_patterns}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="day_of_week" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Bar yAxisId="left" dataKey="query_count" fill={COLORS.purple} opacity={0.8} />
                <Line yAxisId="right" type="monotone" dataKey="resolution_rate" stroke={COLORS.success} strokeWidth={2} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </>
  )
}

// Recommendations Tab Component
function RecommendationsTab({ recommendations }: { recommendations: Recommendations | null }) {
  if (!recommendations) return null

  const { recommendations: recs } = recommendations

  return (
    <div className="space-y-6">
      <div className="card-base">
        <h3 className="text-hierarchy-h3 mb-6">Actionable Recommendations</h3>
        <div className="space-y-4">
          {recs.map((rec, index) => (
            <div
              key={index}
              className={cn(
                "p-6 rounded-lg border-l-4",
                rec.priority === 'high' && "bg-red-50 border-red-400",
                rec.priority === 'medium' && "bg-yellow-50 border-yellow-400",
                rec.priority === 'low' && "bg-blue-50 border-blue-400"
              )}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h4 className="font-semibold text-gray-900">{rec.title}</h4>
                    <span className={cn(
                      "px-2 py-1 text-xs font-medium rounded-full",
                      rec.priority === 'high' && "bg-red-100 text-red-800",
                      rec.priority === 'medium' && "bg-yellow-100 text-yellow-800",
                      rec.priority === 'low' && "bg-blue-100 text-blue-800"
                    )}>
                      {rec.priority.toUpperCase()}
                    </span>
                    <span className={cn(
                      "px-2 py-1 text-xs font-medium rounded-full",
                      rec.impact === 'High' && "bg-green-100 text-green-800",
                      rec.impact === 'Medium' && "bg-yellow-100 text-yellow-800",
                      rec.impact === 'Low' && "bg-gray-100 text-gray-800"
                    )}>
                      {rec.impact} Impact
                    </span>
                  </div>
                  <p className="text-gray-600 mb-3">{rec.description}</p>
                  <div className="flex items-center gap-2 text-sm text-gray-500">
                    <Lightbulb className="h-4 w-4" />
                    <span>Action: {rec.action}</span>
                  </div>
                </div>
                <div className="ml-4">
                  {rec.type === 'training' && <BookOpen className="h-6 w-6 text-blue-600" />}
                  {rec.type === 'coaching' && <Users className="h-6 w-6 text-green-600" />}
                  {rec.type === 'knowledge' && <Lightbulb className="h-6 w-6 text-purple-600" />}
                  {rec.type === 'performance' && <Activity className="h-6 w-6 text-orange-600" />}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// Articles Tab Component
function ArticlesTab({ articleData }: { articleData: ArticlePerformance | null }) {
  if (!articleData) {
    return (
      <div className="card-base text-center py-16">
        <BookOpen className="h-8 w-8 mx-auto mb-4 text-gray-400" />
        <p className="text-hierarchy-body text-gray-500">No article performance data available</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-hierarchy-h2">Article Performance Analysis</h2>
        <p className="text-hierarchy-body text-text-secondary mt-1">
          Knowledge base effectiveness and article impact metrics
        </p>
      </div>

      {/* Article Impact Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {articleData.article_impact.map((impact, index) => (
          <div key={index} className="card-base p-6">
            <h3 className="text-hierarchy-h3 mb-2">{impact.category}</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Articles:</span>
                <span className="font-semibold">{impact.count}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Avg Resolution Rate:</span>
                <span className="font-semibold">{impact.avg_resolution_rate}%</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Top Articles Chart */}
      <div className="card-base p-6">
        <h3 className="text-hierarchy-h3 mb-4">Top Performing Articles</h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={articleData.top_articles}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="article_id" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="impact_score" fill={COLORS.primary} name="Impact Score" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Article Performance Table */}
      <div className="card-base p-6">
        <h3 className="text-hierarchy-h3 mb-4">Article Performance Details</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-medium">Article ID</th>
                <th className="text-left py-3 px-4 font-medium">Query Count</th>
                <th className="text-left py-3 px-4 font-medium">Avg Score</th>
                <th className="text-left py-3 px-4 font-medium">Resolution Rate</th>
                <th className="text-left py-3 px-4 font-medium">Impact Score</th>
              </tr>
            </thead>
            <tbody>
              {articleData.article_performance.slice(0, 10).map((article, index) => (
                <tr key={index} className="border-b border-gray-100">
                  <td className="py-3 px-4 text-sm">{article.article_id}</td>
                  <td className="py-3 px-4 text-sm">{article.query_count}</td>
                  <td className="py-3 px-4 text-sm">{formatScore(article.avg_score)}</td>
                  <td className="py-3 px-4 text-sm">{formatPercentage(article.resolution_rate)}</td>
                  <td className="py-3 px-4 text-sm font-semibold">{article.impact_score}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

// Quality Tab Component
function QualityTab({ qualityData }: { qualityData: QueryQuality | null }) {
  if (!qualityData) {
    return (
      <div className="card-base text-center py-16">
        <Target className="h-8 w-8 mx-auto mb-4 text-gray-400" />
        <p className="text-hierarchy-body text-gray-500">No query quality data available</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-hierarchy-h2">Query Quality Analysis</h2>
        <p className="text-hierarchy-body text-text-secondary mt-1">
          Query performance distribution and quality metrics
        </p>
      </div>

      {/* Quality Distribution Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Quality Distribution */}
        <div className="card-base p-6">
          <h3 className="text-hierarchy-h3 mb-4">Quality Distribution</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={qualityData.quality_distribution}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ quality, percentage }) => `${quality}: ${percentage}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="count"
                >
                  {qualityData.quality_distribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={[COLORS.primary, COLORS.success, COLORS.warning, COLORS.danger][index % 4]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Diagnosis Breakdown */}
        <div className="card-base p-6">
          <h3 className="text-hierarchy-h3 mb-4">Diagnosis Breakdown</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={qualityData.diagnosis_breakdown}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="diagnosis" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="percentage" fill={COLORS.secondary} name="Percentage" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Score Trends */}
      <div className="card-base p-6">
        <h3 className="text-hierarchy-h3 mb-4">Score Distribution</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={qualityData.score_trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="range" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="percentage" fill={COLORS.teal} name="Percentage" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Quality Metrics Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {qualityData.quality_distribution.map((quality, index) => (
          <div key={index} className="card-base p-6">
            <h3 className="text-hierarchy-h3 mb-2">{quality.quality}</h3>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Count:</span>
                <span className="font-semibold">{quality.count}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Percentage:</span>
                <span className="font-semibold">{quality.percentage}%</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

// Enhanced Metric Card Component
function EnhancedMetricCard({ 
  title, 
  value, 
  delta, 
  icon, 
  color = 'primary' 
}: { 
  title: string; 
  value: string; 
  delta?: number; 
  icon?: React.ReactNode; 
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'danger';
}) {
  const colorClasses = {
    primary: 'text-primary',
    secondary: 'text-secondary',
    success: 'text-success',
    warning: 'text-warning',
    danger: 'text-danger'
  }

  const getDeltaIcon = (delta?: number) => {
    if (delta === undefined) return <Minus className="h-4 w-4" />
    if (delta > 0) return <ArrowUpRight className="h-4 w-4 text-success" />
    if (delta < 0) return <ArrowDownRight className="h-4 w-4 text-danger" />
    return <Minus className="h-4 w-4" />
  }

  return (
    <div className="card-base">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-hierarchy-caption text-text-secondary">{title}</p>
          <p className={`text-2xl font-bold ${colorClasses[color]}`}>{value}</p>
          {delta !== undefined && (
            <div className="flex items-center mt-1">
              {getDeltaIcon(delta)}
              <span className={cn(
                "text-sm font-medium ml-1",
                delta > 0 ? "text-success" : delta < 0 ? "text-danger" : "text-gray-500"
              )}>
                {delta > 0 ? '+' : ''}{delta.toFixed(1)}%
              </span>
            </div>
          )}
        </div>
        {icon && (
          <div className={`p-3 rounded-lg bg-${color}-100 ${colorClasses[color]}`}>
            {icon}
          </div>
        )}
      </div>
    </div>
  )
} 