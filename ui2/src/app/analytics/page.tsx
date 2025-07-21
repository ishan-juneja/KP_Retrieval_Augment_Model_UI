/**
 * Analytics Dashboard Page
 * Comprehensive analytics and performance metrics using real CSV data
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
  RefreshCw
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Area,
  AreaChart
} from 'recharts'

import { QueryAnalysisResult } from '@/types'
import { 
  parseCSVData, 
  calculateAnalyticsSummary, 
  getDiagnosisDistribution,
  getQualityDistribution,
  getScoreDistribution,
  getArticlePerformance,
  SAMPLE_CSV_DATA
} from '@/lib/data'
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
  const [analyticsData, setAnalyticsData] = useState<QueryAnalysisResult[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [timeFilter, setTimeFilter] = useState('all')

  // Load data on component mount
  useEffect(() => {
    loadAnalyticsData()
  }, [])

  const loadAnalyticsData = async () => {
    setIsLoading(true)
    try {
      // In a real app, this would fetch from your API
      // For now, we'll use the sample data and simulate loading from CSV
      const data = parseCSVData(SAMPLE_CSV_DATA)
      setAnalyticsData(data)
    } catch (error) {
      console.error('Failed to load analytics data:', error)
    } finally {
      setIsLoading(false)
    }
  }

  // Calculate analytics
  const summary = calculateAnalyticsSummary(analyticsData)
  const diagnosisData = getDiagnosisDistribution(analyticsData)
  const qualityData = getQualityDistribution(analyticsData)
  const scoreDistribution = getScoreDistribution(analyticsData, 'top_score')
  const articlePerformance = getArticlePerformance(analyticsData)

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

  return (
    <div className="min-h-screen bg-light_gray">
      {/* Page Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <h1 className="text-hierarchy-h1">Analytics Dashboard</h1>
            <div className="flex items-center gap-4">
              <select 
                value={timeFilter}
                onChange={(e) => setTimeFilter(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary"
              >
                <option value="all">All Time</option>
                <option value="30d">Last 30 Days</option>
                <option value="7d">Last 7 Days</option>
                <option value="1d">Today</option>
              </select>
              <button 
                onClick={loadAnalyticsData}
                className="flex items-center gap-2 px-4 py-2 bg-secondary text-white rounded-lg hover:bg-primary transition-colors"
              >
                <RefreshCw className="h-4 w-4" />
                Refresh
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="card-base">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-hierarchy-caption">Total Queries</p>
                <p className="text-2xl font-bold text-primary">{summary.totalQueries.toLocaleString()}</p>
              </div>
              <div className="p-3 bg-blue-100 rounded-lg">
                <TrendingUp className="h-6 w-6 text-secondary" />
              </div>
            </div>
          </div>

          <div className="card-base">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-hierarchy-caption">Avg Top Score</p>
                <p className="text-2xl font-bold text-primary">{formatScore(summary.avgTopScore)}</p>
              </div>
              <div className="p-3 bg-green-100 rounded-lg">
                <Target className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </div>

          <div className="card-base">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-hierarchy-caption">Resolved Queries</p>
                <p className="text-2xl font-bold text-primary">{formatPercentage(summary.resolvedPercentage / 100)}</p>
              </div>
              <div className="p-3 bg-green-100 rounded-lg">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </div>

          <div className="card-base">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-hierarchy-caption">Threshold Met</p>
                <p className="text-2xl font-bold text-primary">{formatPercentage(summary.thresholdMetPercentage / 100)}</p>
              </div>
              <div className="p-3 bg-yellow-100 rounded-lg">
                <AlertCircle className="h-6 w-6 text-yellow-600" />
              </div>
            </div>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Diagnosis Distribution */}
          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-4">Query Diagnosis Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={diagnosisData}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                  label={({ name, percentage }) => `${name}: ${percentage}%`}
                >
                  {diagnosisData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={Object.values(COLORS)[index % Object.values(COLORS).length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Quality Distribution */}
          <div className="card-base">
            <h3 className="text-hierarchy-h3 mb-4">Query Quality Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={qualityData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill={COLORS.secondary} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Score Distribution */}
        <div className="card-base mb-8">
          <h3 className="text-hierarchy-h3 mb-4">Score Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={scoreDistribution}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="range" />
              <YAxis />
              <Tooltip />
              <Area 
                type="monotone" 
                dataKey="count" 
                stroke={COLORS.primary} 
                fill={COLORS.secondary}
                fillOpacity={0.6}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Article Performance Table */}
        <div className="card-base">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-hierarchy-h3">Top Performing Articles</h3>
            <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-light_gray transition-colors">
              <Download className="h-4 w-4" />
              Export
            </button>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Article ID</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Query Count</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Avg Score</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Resolution Rate</th>
                  <th className="text-left py-3 px-4 font-medium text-text-primary">Performance</th>
                </tr>
              </thead>
              <tbody>
                {articlePerformance.map((article, index) => (
                  <tr key={article.articleId} className="border-b border-gray-100 hover:bg-light_gray">
                    <td className="py-3 px-4">
                      <div className="font-medium text-primary">{article.articleId}</div>
                    </td>
                    <td className="py-3 px-4">{article.queryCount}</td>
                    <td className="py-3 px-4">{formatScore(article.avgTopScore)}</td>
                    <td className="py-3 px-4">{formatPercentage(article.resolvedRate / 100)}</td>
                    <td className="py-3 px-4">
                      <div className="flex items-center">
                        <div className="w-16 bg-gray-200 rounded-full h-2 mr-2">
                          <div 
                            className="bg-secondary h-2 rounded-full" 
                            style={{ width: `${Math.min(article.avgTopScore * 100, 100)}%` }}
                          ></div>
                        </div>
                        <span className="text-hierarchy-caption">{formatScore(article.avgTopScore)}</span>
                      </div>
                    </td>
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