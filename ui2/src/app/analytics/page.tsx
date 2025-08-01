/**
 * Analytics Dashboard Page
 * Comprehensive analytics and performance metrics using real API data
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
  Activity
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
  AreaChart
} from 'recharts'

import { 
  QueryAnalysisResult, 
  DashboardKPIs, 
  ChartData,
  ScoreDistribution,
  DiagnosisDistribution,
  TimeSeriesData,
  ArticlePerformanceData
} from '@/types'
import { formatPercentage, formatScore, cn } from '@/lib/utils'

const COLORS = {
  primary: '#0D1B3D',
  secondary: '#4A90E2', 
  accent: '#FFD700',
  success: '#10B981',
  warning: '#F59E0B',
  error: '#EF4444',
  purple: '#8B5CF6',
  teal: '#14B8A6'
}

export default function AnalyticsPage() {
  const [kpis, setKpis] = useState<DashboardKPIs | null>(null)
  const [chartData, setChartData] = useState<ChartData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [timeFilter, setTimeFilter] = useState('30d')

  // Load data on component mount
  useEffect(() => {
    loadAnalyticsData()
  }, [timeFilter])

  const loadAnalyticsData = async () => {
    setIsLoading(true)
    setError(null)
    
    try {
      // Load KPIs
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const kpisResponse = await fetch(`${API_BASE_URL}/api/v1/analysis/dashboard/kpis`)
      if (!kpisResponse.ok) throw new Error('Failed to load KPIs')
      const kpisData = await kpisResponse.json()
      setKpis(kpisData)

      // Load chart data
              const chartsResponse = await fetch(`${API_BASE_URL}/api/v1/analysis/dashboard/charts`)
      if (!chartsResponse.ok) throw new Error('Failed to load chart data')
      const chartsData = await chartsResponse.json()
      setChartData(chartsData)
      
    } catch (error) {
      console.error('Failed to load analytics data:', error)
      setError('Failed to load analytics data. Please try again.')
      
      // Fallback to mock data for demo
      setKpis({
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
      })
      
      setChartData({
        score_distribution: [
          { score_range: "0.0-0.2", count: 125, percentage: 8.1 },
          { score_range: "0.2-0.4", count: 342, percentage: 22.2 },
          { score_range: "0.4-0.6", count: 456, percentage: 29.6 },
          { score_range: "0.6-0.8", count: 398, percentage: 25.8 },
          { score_range: "0.8-1.0", count: 219, percentage: 14.2 }
        ],
        diagnosis_distribution: [
          { diagnosis: "resolved", count: 1210, percentage: 78.5, color: "#10B981" },
          { diagnosis: "unclear_query", count: 185, percentage: 12.0, color: "#F59E0B" },
          { diagnosis: "kb_missing", count: 98, percentage: 6.4, color: "#EF4444" },
          { diagnosis: "both_possible", count: 47, percentage: 3.1, color: "#8B5CF6" }
        ],
        time_series: [
          { date: "2024-01-01", query_count: 45, avg_top_score: 0.82, avg_answer_score: 0.78, resolved_count: 35 },
          { date: "2024-01-02", query_count: 52, avg_top_score: 0.85, avg_answer_score: 0.81, resolved_count: 41 },
          { date: "2024-01-03", query_count: 38, avg_top_score: 0.79, avg_answer_score: 0.75, resolved_count: 30 },
          { date: "2024-01-04", query_count: 61, avg_top_score: 0.88, avg_answer_score: 0.84, resolved_count: 48 },
          { date: "2024-01-05", query_count: 47, avg_top_score: 0.83, avg_answer_score: 0.79, resolved_count: 37 }
        ],
        article_performance: [
          { article_id: "1", article_title: "Vacation Policy", query_count: 156, avg_top_score: 0.87, avg_answer_score: 0.82, resolved_rate: 85.2 },
          { article_id: "2", article_title: "Sick Leave Guidelines", query_count: 134, avg_top_score: 0.84, avg_answer_score: 0.79, resolved_rate: 78.3 },
          { article_id: "3", article_title: "Benefits Overview", query_count: 98, avg_top_score: 0.81, avg_answer_score: 0.76, resolved_rate: 72.4 }
        ]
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
            <h1 className="text-hierarchy-h1">Analytics Dashboard</h1>
          </div>
        </div>
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="card-base text-center py-16">
            <RefreshCw className="h-8 w-8 mx-auto mb-4 text-secondary animate-spin" />
            <p className="text-hierarchy-body">Loading analytics data...</p>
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
            <h1 className="text-hierarchy-h1">Analytics Dashboard</h1>
          </div>
        </div>
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="card-base text-center py-16">
            <AlertCircle className="h-8 w-8 mx-auto mb-4 text-error" />
            <p className="text-hierarchy-body text-error mb-4">{error}</p>
            <button onClick={loadAnalyticsData} className="btn-primary">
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
              <h1 className="text-hierarchy-h1">Analytics Dashboard</h1>
              <p className="text-hierarchy-body text-text-secondary mt-1">
                Comprehensive performance metrics and insights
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
              <button onClick={loadAnalyticsData} className="btn-secondary">
                <RefreshCw className="h-4 w-4" />
                Refresh
              </button>
              <a href="/analytics/enhanced" className="btn-primary">
                <BarChart3 className="h-4 w-4" />
                Enhanced Analytics
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* KPIs */}
        {kpis && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <MetricCard
              title="Total Queries"
              value={kpis.total_queries.toLocaleString()}
              delta={kpis.period_comparison?.queries_change}
              icon={<Activity className="h-5 w-5" />}
              color="primary"
            />
            <MetricCard
              title="Avg Top Score"
              value={formatScore(kpis.avg_top_score)}
              delta={kpis.period_comparison?.score_change}
              icon={<Target className="h-5 w-5" />}
              color="secondary"
            />
            <MetricCard
              title="Resolution Rate"
              value={formatPercentage(kpis.resolved_percentage)}
              delta={kpis.period_comparison?.resolution_change}
              icon={<CheckCircle className="h-5 w-5" />}
              color="success"
            />
            <MetricCard
              title="Threshold Met"
              value={formatPercentage(kpis.threshold_met_percentage)}
              icon={<BarChart3 className="h-5 w-5" />}
              color="accent"
            />
          </div>
        )}

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Score Distribution */}
          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-6">Score Distribution</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData?.score_distribution || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="score_range" />
                  <YAxis />
                  <Tooltip formatter={(value) => [value, 'Count']} />
                  <Bar dataKey="count" fill={COLORS.secondary} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Diagnosis Distribution */}
          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-6">Query Diagnosis</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <RechartsPieChart>
                  <Pie
                    data={chartData?.diagnosis_distribution || []}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ diagnosis, percentage }) => `${diagnosis}: ${percentage.toFixed(1)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="count"
                  >
                    {chartData?.diagnosis_distribution?.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value, name) => [value, 'Count']} />
                </RechartsPieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Time Series Chart */}
        <div className="card-base mb-8">
          <h3 className="text-hierarchy-h3 mb-6">Performance Trends</h3>
          <div className="h-96">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData?.time_series || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Area
                  yAxisId="left"
                  type="monotone"
                  dataKey="avg_top_score"
                  stroke={COLORS.secondary}
                  fill={COLORS.secondary}
                  fillOpacity={0.3}
                  name="Avg Top Score"
                />
                <Area
                  yAxisId="right"
                  type="monotone"
                  dataKey="query_count"
                  stroke={COLORS.primary}
                  fill={COLORS.primary}
                  fillOpacity={0.3}
                  name="Query Count"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Article Performance */}
        <div className="card-base">
          <h3 className="text-hierarchy-h3 mb-6">Top Performing Articles</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">Article</th>
                  <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">Query Count</th>
                  <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">Avg Top Score</th>
                  <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">Avg Answer Score</th>
                  <th className="text-left py-3 px-4 font-medium text-hierarchy-caption text-text-secondary">Resolution Rate</th>
                </tr>
              </thead>
              <tbody>
                {chartData?.article_performance?.map((article) => (
                  <tr key={article.article_id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-4 px-4">
                      <div className="font-medium">{article.article_title}</div>
                      <div className="text-sm text-gray-500">ID: {article.article_id}</div>
                    </td>
                    <td className="py-4 px-4">{article.query_count}</td>
                    <td className="py-4 px-4">{formatScore(article.avg_top_score)}</td>
                    <td className="py-4 px-4">{formatScore(article.avg_answer_score)}</td>
                    <td className="py-4 px-4">{formatPercentage(article.resolved_rate)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}

// Helper Components
function MetricCard({ 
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
  color?: 'primary' | 'secondary' | 'accent' | 'success' | 'warning' | 'error';
}) {
  const colorClasses = {
    primary: 'text-primary',
    secondary: 'text-secondary',
    accent: 'text-accent',
    success: 'text-success',
    warning: 'text-warning',
    error: 'text-error'
  }

  return (
    <div className="card-base">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-hierarchy-caption text-text-secondary">{title}</p>
          <p className={`text-2xl font-bold ${colorClasses[color]}`}>{value}</p>
          {delta !== undefined && (
            <div className="flex items-center mt-1">
              <TrendingUp className={cn(
                "h-4 w-4 mr-1",
                delta >= 0 ? "text-success" : "text-error"
              )} />
              <span className={cn(
                "text-sm font-medium",
                delta >= 0 ? "text-success" : "text-error"
              )}>
                {delta >= 0 ? '+' : ''}{delta.toFixed(1)}%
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