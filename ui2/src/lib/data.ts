/**
 * Data processing utilities for CSV data and analytics
 * Handles parsing and analysis of the query_analysis_results.csv
 */

import Papa from 'papaparse'
import { QueryAnalysisResult, QueryDiagnosis, QueryQuality, AnswerLabel } from '@/types'

// Raw CSV data structure matching the actual file
interface CSVRow {
  query_id: string
  user_query: string
  top_score: string
  avg_score: string
  top_match_article_id: string
  top_match_segment_type: string
  retrieved_segments: string
  retrieved_article_ids: string
  matched_score_threshold: string
  answer_provided: string
  llm_answer: string
  query_quality: string
  query_diagnosis: string
  answer_score: string
  answer_label: string
  kb_recommendation: string
}

/**
 * Parse CSV data into typed QueryAnalysisResult objects
 */
export function parseCSVData(csvText: string): QueryAnalysisResult[] {
  const result = Papa.parse<CSVRow>(csvText, {
    header: false,
    skipEmptyLines: true,
  })

  if (result.errors.length > 0) {
    console.error('CSV parsing errors:', result.errors)
  }

  // Skip header row and process data
  return result.data.slice(1).map((row: any, index) => {
    try {
      // Parse JSON strings
      let retrievedSegments = []
      let retrievedArticleIds = []
      
      try {
        retrievedSegments = JSON.parse(row[6] || '[]')
      } catch (e) {
        console.warn(`Failed to parse retrieved_segments for row ${index}:`, row[6])
      }
      
      try {
        retrievedArticleIds = JSON.parse(row[7] || '[]')
      } catch (e) {
        console.warn(`Failed to parse retrieved_article_ids for row ${index}:`, row[7])
      }

      return {
        id: `csv_${index}`,
        query_id: row[0] || '',
        user_query: row[1] || '',
        top_score: parseFloat(row[2]) || 0,
        avg_score: parseFloat(row[3]) || 0,
        top_match_article_id: row[4] || '',
        top_match_segment_type: row[5] || '',
        retrieved_segments: retrievedSegments,
        retrieved_article_ids: retrievedArticleIds,
        matched_score_threshold: row[8] === 'True',
        answer_provided: row[9] === 'True',
        llm_answer: row[10] || '',
        query_quality: row[11] as QueryQuality || 'uncertain',
        query_diagnosis: row[12] as QueryDiagnosis || 'uncertain',
        answer_score: parseFloat(row[13]) || 0,
        answer_label: row[14] as AnswerLabel || 'NO',
        kb_recommendation: row[15] || '',
        created_at: new Date().toISOString(),
      } as QueryAnalysisResult
    } catch (error) {
      console.error(`Error processing row ${index}:`, error, row)
      return null
    }
  }).filter(Boolean) as QueryAnalysisResult[]
}

/**
 * Calculate analytics summary from query results
 */
export function calculateAnalyticsSummary(data: QueryAnalysisResult[]) {
  if (data.length === 0) {
    return {
      totalQueries: 0,
      avgTopScore: 0,
      avgAnswerScore: 0,
      resolvedCount: 0,
      resolvedPercentage: 0,
      thresholdMetPercentage: 0,
      answerProvidedPercentage: 0,
    }
  }

  const totalQueries = data.length
  const avgTopScore = data.reduce((sum, q) => sum + (q.top_score || 0), 0) / totalQueries
  const avgAnswerScore = data.reduce((sum, q) => sum + (q.answer_score || 0), 0) / totalQueries
  const resolvedCount = data.filter(q => q.query_diagnosis === 'resolved').length
  const resolvedPercentage = (resolvedCount / totalQueries) * 100
  const thresholdMetCount = data.filter(q => q.matched_score_threshold).length
  const thresholdMetPercentage = (thresholdMetCount / totalQueries) * 100
  const answerProvidedCount = data.filter(q => q.answer_provided).length
  const answerProvidedPercentage = (answerProvidedCount / totalQueries) * 100

  return {
    totalQueries,
    avgTopScore,
    avgAnswerScore,
    resolvedCount,
    resolvedPercentage,
    thresholdMetPercentage,
    answerProvidedPercentage,
  }
}

/**
 * Prepare data for diagnosis distribution pie chart
 */
export function getDiagnosisDistribution(data: QueryAnalysisResult[]) {
  const counts: Record<string, number> = {}
  
  data.forEach(query => {
    const diagnosis = query.query_diagnosis || 'uncertain'
    counts[diagnosis] = (counts[diagnosis] || 0) + 1
  })

  return Object.entries(counts).map(([diagnosis, count]) => ({
    name: diagnosis.replace('_', ' ').toUpperCase(),
    value: count,
    percentage: ((count / data.length) * 100).toFixed(1),
  }))
}

/**
 * Prepare data for query quality distribution
 */
export function getQualityDistribution(data: QueryAnalysisResult[]) {
  const counts: Record<string, number> = {}
  
  data.forEach(query => {
    const quality = query.query_quality || 'uncertain'
    counts[quality] = (counts[quality] || 0) + 1
  })

  return Object.entries(counts).map(([quality, count]) => ({
    name: quality.replace('_', ' ').toUpperCase(),
    value: count,
    percentage: ((count / data.length) * 100).toFixed(1),
  }))
}

/**
 * Prepare data for score distribution histogram
 */
export function getScoreDistribution(data: QueryAnalysisResult[], scoreField: 'top_score' | 'answer_score') {
  const bins = Array.from({ length: 10 }, (_, i) => ({
    range: `${(i * 0.1).toFixed(1)}-${((i + 1) * 0.1).toFixed(1)}`,
    count: 0,
    percentage: 0,
  }))

  data.forEach(query => {
    const score = query[scoreField] || 0
    const binIndex = Math.min(Math.floor(score * 10), 9)
    bins[binIndex].count++
  })

  // Calculate percentages
  bins.forEach(bin => {
    bin.percentage = data.length > 0 ? (bin.count / data.length) * 100 : 0
  })

  return bins
}

/**
 * Get article performance data
 */
export function getArticlePerformance(data: QueryAnalysisResult[]) {
  const articleStats: Record<string, {
    queryCount: number
    totalTopScore: number
    totalAnswerScore: number
    resolvedCount: number
  }> = {}

  data.forEach(query => {
    const articleId = query.top_match_article_id || 'unknown'
    
    if (!articleStats[articleId]) {
      articleStats[articleId] = {
        queryCount: 0,
        totalTopScore: 0,
        totalAnswerScore: 0,
        resolvedCount: 0,
      }
    }

    articleStats[articleId].queryCount++
    articleStats[articleId].totalTopScore += query.top_score || 0
    articleStats[articleId].totalAnswerScore += query.answer_score || 0
    
    if (query.query_diagnosis === 'resolved') {
      articleStats[articleId].resolvedCount++
    }
  })

  return Object.entries(articleStats)
    .map(([articleId, stats]) => ({
      articleId,
      title: articleId, // Could be enhanced with actual article titles
      queryCount: stats.queryCount,
      avgTopScore: stats.totalTopScore / stats.queryCount,
      avgAnswerScore: stats.totalAnswerScore / stats.queryCount,
      resolvedRate: (stats.resolvedCount / stats.queryCount) * 100,
    }))
    .sort((a, b) => b.queryCount - a.queryCount) // Sort by query count descending
    .slice(0, 10) // Top 10 articles
}

/**
 * Sample CSV data for development/testing
 */
export const SAMPLE_CSV_DATA = `query_id,user_query,top_score,avg_score,top_match_article_id,top_match_segment_type,retrieved_segments,retrieved_article_ids,matched_score_threshold,answer_provided,llm_answer,query_quality,query_diagnosis,answer_score,answer_label,kb_recommendation
1,What is the leave accrual audit?,0.582404733,0.46376996639999996,ka03j000000F6dDAAS,body,"[{'segment': 'body', 'score': 0.582404733}, {'segment': 'title', 'score': 0.552924097}]","['ka06e000000x9k1AAA', 'ka06e000000xA3hAAE']",False,True,The Leave Accrual Audit is a process that ensures accurate tracking and adjustment of leave accruals for employees.,well_structured_query,resolved,1.0,YES,Update the paragraph to provide a clearer explanation of what the Leave Accrual Audit entails.
2,How do I request vacation time?,0.742,0.678,ka03j000000F6dDBBB,title,"[{'segment': 'title', 'score': 0.742}, {'segment': 'body', 'score': 0.614}]","['ka06e000000x9k1BBB', 'ka06e000000xA3hBBB']",True,True,To request vacation time you need to submit a request through the employee portal.,well_structured_query,resolved,0.9,YES,Add more detailed steps for the vacation request process.
3,What are the benefits?,0.423,0.389,ka03j000000F6dDCCC,body,"[{'segment': 'body', 'score': 0.423}, {'segment': 'title', 'score': 0.355}]","['ka06e000000x9k1CCC']",False,True,We offer comprehensive benefits including health insurance and retirement plans.,vague_query,unclear_query,0.6,PARTIAL,Query is too vague - needs more specific information about which benefits.` 