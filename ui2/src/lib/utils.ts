/**
 * Utility functions for the KP RAG Dashboard
 * Contains helper functions for styling, formatting, and common operations
 */

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { 
  QueryDiagnosis, 
  QueryQuality, 
  AnswerLabel, 
  BatchJobStatus,
  QueryAnalysisResult 
} from "@/types";

// ==================== Class Name Utilities ====================

/**
 * Combines class names using clsx and tailwind-merge
 * Ensures Tailwind classes are properly merged without conflicts
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// ==================== Formatting Utilities ====================

/**
 * Format a number as a percentage with specified decimal places
 */
export function formatPercentage(value: number, decimals: number = 1): string {
  return `${(value * 100).toFixed(decimals)}%`;
}

/**
 * Format a number with thousands separators
 */
export function formatNumber(value: number): string {
  return new Intl.NumberFormat('en-US').format(value);
}

/**
 * Format a score to 3 decimal places
 */
export function formatScore(score: number): string {
  return score.toFixed(3);
}

/**
 * Format timestamp to readable date string
 */
export function formatDateTime(timestamp: string): string {
  const date = new Date(timestamp);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Format relative time (e.g., "2 hours ago")
 */
export function formatRelativeTime(timestamp: string): string {
  const date = new Date(timestamp);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffSecs = Math.floor(diffMs / 1000);
  const diffMins = Math.floor(diffSecs / 60);
  const diffHours = Math.floor(diffMins / 60);
  const diffDays = Math.floor(diffHours / 24);

  if (diffSecs < 60) return 'just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  
  return formatDateTime(timestamp);
}

/**
 * Truncate text to specified length with ellipsis
 */
export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}

/**
 * Convert camelCase or snake_case to Title Case
 */
export function toTitleCase(str: string): string {
  return str
    .replace(/[_-]/g, ' ')
    .replace(/([A-Z])/g, ' $1')
    .replace(/^./, (match) => match.toUpperCase())
    .trim();
}

// ==================== Status & Badge Utilities ====================

/**
 * Get color class for diagnosis status
 */
export function getDiagnosisColor(diagnosis: QueryDiagnosis): string {
  const colorMap: Record<QueryDiagnosis, string> = {
    resolved: 'bg-green-100 text-green-800 border-green-200',
    unclear_query: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    kb_missing: 'bg-red-100 text-red-800 border-red-200',
    both_possible: 'bg-blue-100 text-blue-800 border-blue-200',
    hallucination: 'bg-purple-100 text-purple-800 border-purple-200',
    uncertain: 'bg-gray-100 text-gray-800 border-gray-200',
  };
  return colorMap[diagnosis] || colorMap.uncertain;
}

/**
 * Get color class for query quality
 */
export function getQueryQualityColor(quality: QueryQuality): string {
  const colorMap: Record<QueryQuality, string> = {
    well_structured_query: 'bg-green-100 text-green-800 border-green-200',
    unstructured_query: 'bg-orange-100 text-orange-800 border-orange-200',
    vague_query: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    general_conversation: 'bg-gray-100 text-gray-800 border-gray-200',
  };
  return colorMap[quality] || colorMap.general_conversation;
}

/**
 * Get color class for answer label
 */
export function getAnswerLabelColor(label: AnswerLabel): string {
  const colorMap: Record<AnswerLabel, string> = {
    YES: 'bg-green-100 text-green-800 border-green-200',
    PARTIAL: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    NO: 'bg-red-100 text-red-800 border-red-200',
  };
  return colorMap[label];
}

/**
 * Get color class for batch job status
 */
export function getBatchStatusColor(status: BatchJobStatus): string {
  const colorMap: Record<BatchJobStatus, string> = {
    pending: 'bg-gray-100 text-gray-800 border-gray-200',
    processing: 'bg-blue-100 text-blue-800 border-blue-200',
    completed: 'bg-green-100 text-green-800 border-green-200',
    failed: 'bg-red-100 text-red-800 border-red-200',
    cancelled: 'bg-orange-100 text-orange-800 border-orange-200',
  };
  return colorMap[status];
}

/**
 * Get score-based color class
 */
export function getScoreColor(score: number): string {
  if (score >= 0.8) return 'text-green-600';
  if (score >= 0.6) return 'text-yellow-600';
  if (score >= 0.4) return 'text-orange-600';
  return 'text-red-600';
}

// ==================== Data Processing Utilities ====================

/**
 * Calculate summary statistics for query analysis results
 */
export function calculateQuerySummary(queries: QueryAnalysisResult[]) {
  if (queries.length === 0) {
    return {
      total: 0,
      avgTopScore: 0,
      avgAnswerScore: 0,
      resolvedCount: 0,
      resolvedPercentage: 0,
      highScoreCount: 0,
      lowScoreCount: 0,
    };
  }

  const total = queries.length;
  const avgTopScore = queries.reduce((sum, q) => sum + q.top_score, 0) / total;
  const avgAnswerScore = queries.reduce((sum, q) => sum + q.answer_score, 0) / total;
  const resolvedCount = queries.filter(q => q.query_diagnosis === 'resolved').length;
  const resolvedPercentage = (resolvedCount / total) * 100;
  const highScoreCount = queries.filter(q => q.top_score >= 0.8).length;
  const lowScoreCount = queries.filter(q => q.top_score < 0.5).length;

  return {
    total,
    avgTopScore,
    avgAnswerScore,
    resolvedCount,
    resolvedPercentage,
    highScoreCount,
    lowScoreCount,
  };
}

/**
 * Group query results by diagnosis
 */
export function groupByDiagnosis(queries: QueryAnalysisResult[]) {
  return queries.reduce((acc, query) => {
    const diagnosis = query.query_diagnosis;
    if (!acc[diagnosis]) acc[diagnosis] = [];
    acc[diagnosis].push(query);
    return acc;
  }, {} as Record<QueryDiagnosis, QueryAnalysisResult[]>);
}

/**
 * Filter queries based on multiple criteria
 */
export function filterQueries(
  queries: QueryAnalysisResult[],
  filters: {
    diagnosis?: QueryDiagnosis[];
    quality?: QueryQuality[];
    minScore?: number;
    maxScore?: number;
    searchText?: string;
    articleIds?: string[];
  }
): QueryAnalysisResult[] {
  return queries.filter(query => {
    // Filter by diagnosis
    if (filters.diagnosis && filters.diagnosis.length > 0) {
      if (!filters.diagnosis.includes(query.query_diagnosis)) return false;
    }

    // Filter by quality
    if (filters.quality && filters.quality.length > 0) {
      if (!filters.quality.includes(query.query_quality)) return false;
    }

    // Filter by score range
    if (filters.minScore !== undefined && query.top_score < filters.minScore) return false;
    if (filters.maxScore !== undefined && query.top_score > filters.maxScore) return false;

    // Filter by search text
    if (filters.searchText) {
      const searchLower = filters.searchText.toLowerCase();
      const queryLower = query.user_query.toLowerCase();
      const answerLower = query.llm_answer.toLowerCase();
      const recLower = query.kb_recommendation.toLowerCase();
      
      if (!queryLower.includes(searchLower) && 
          !answerLower.includes(searchLower) && 
          !recLower.includes(searchLower)) {
        return false;
      }
    }

    // Filter by article IDs
    if (filters.articleIds && filters.articleIds.length > 0) {
      if (!filters.articleIds.includes(query.top_match_article_id)) return false;
    }

    return true;
  });
}

// ==================== Chart Data Utilities ====================

/**
 * Prepare data for score distribution histogram
 */
export function prepareScoreDistribution(queries: QueryAnalysisResult[], scoreField: 'top_score' | 'answer_score') {
  const bins = Array.from({ length: 10 }, (_, i) => ({
    range: `${(i * 0.1).toFixed(1)}-${((i + 1) * 0.1).toFixed(1)}`,
    count: 0,
  }));

  queries.forEach(query => {
    const score = query[scoreField];
    const binIndex = Math.min(Math.floor(score * 10), 9);
    bins[binIndex].count++;
  });

  return bins;
}

/**
 * Prepare data for diagnosis pie chart
 */
export function prepareDiagnosisData(queries: QueryAnalysisResult[]) {
  const counts = groupByDiagnosis(queries);
  const total = queries.length;

  return Object.entries(counts).map(([diagnosis, queryList]) => ({
    diagnosis: diagnosis as QueryDiagnosis,
    count: queryList.length,
    percentage: (queryList.length / total) * 100,
    color: getDiagnosisColor(diagnosis as QueryDiagnosis),
  }));
}

// ==================== Validation Utilities ====================

/**
 * Validate CSV structure for batch upload
 */
export function validateCSVStructure(csvData: any[]): { valid: boolean; errors: string[] } {
  const errors: string[] = [];
  
  if (!Array.isArray(csvData) || csvData.length === 0) {
    errors.push('CSV data is empty or invalid');
    return { valid: false, errors };
  }

  const requiredColumns = ['query_id', 'user_query'];
  const firstRow = csvData[0];
  
  requiredColumns.forEach(column => {
    if (!(column in firstRow)) {
      errors.push(`Missing required column: ${column}`);
    }
  });

  // Check for duplicate query_ids
  const queryIds = csvData.map(row => row.query_id).filter(Boolean);
  const uniqueIds = new Set(queryIds);
  if (queryIds.length !== uniqueIds.size) {
    errors.push('Duplicate query_id values found');
  }

  // Check for empty values
  csvData.forEach((row, index) => {
    if (!row.query_id) {
      errors.push(`Row ${index + 1}: Missing query_id`);
    }
    if (!row.user_query) {
      errors.push(`Row ${index + 1}: Missing user_query`);
    }
  });

  return { valid: errors.length === 0, errors };
}

// ==================== Local Storage Utilities ====================

/**
 * Save data to localStorage with error handling
 */
export function saveToLocalStorage<T>(key: string, data: T): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(data));
    return true;
  } catch (error) {
    console.error('Failed to save to localStorage:', error);
    return false;
  }
}

/**
 * Load data from localStorage with error handling
 */
export function loadFromLocalStorage<T>(key: string, defaultValue: T): T {
  try {
    const item = localStorage.getItem(key);
    return item ? JSON.parse(item) : defaultValue;
  } catch (error) {
    console.error('Failed to load from localStorage:', error);
    return defaultValue;
  }
}

// ==================== File Utilities ====================

/**
 * Convert file to base64 string
 */
export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
      const result = reader.result as string;
      // Remove the data URL prefix (data:text/csv;base64,)
      const base64 = result.split(',')[1];
      resolve(base64);
    };
    reader.onerror = error => reject(error);
  });
}

/**
 * Download data as CSV file
 */
export function downloadCSV(data: any[], filename: string): void {
  if (data.length === 0) return;

  const headers = Object.keys(data[0]);
  const csvContent = [
    headers.join(','),
    ...data.map(row => 
      headers.map(header => {
        const value = row[header];
        // Escape commas and quotes in CSV values
        return typeof value === 'string' && (value.includes(',') || value.includes('"'))
          ? `"${value.replace(/"/g, '""')}"`
          : value;
      }).join(',')
    )
  ].join('\n');

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  
  link.setAttribute('href', url);
  link.setAttribute('download', filename);
  link.style.visibility = 'hidden';
  
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

// ==================== URL/Query Parameter Utilities ====================

/**
 * Convert object to URL search parameters
 */
export function objectToSearchParams(obj: Record<string, any>): URLSearchParams {
  const params = new URLSearchParams();
  
  Object.entries(obj).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      if (Array.isArray(value)) {
        value.forEach(v => params.append(key, String(v)));
      } else {
        params.set(key, String(value));
      }
    }
  });
  
  return params;
}

/**
 * Convert URL search parameters to object
 */
export function searchParamsToObject(params: URLSearchParams): Record<string, any> {
  const obj: Record<string, any> = {};
  
  params.forEach((value, key) => {
    if (obj[key]) {
      // If key already exists, convert to array
      if (Array.isArray(obj[key])) {
        obj[key].push(value);
      } else {
        obj[key] = [obj[key], value];
      }
    } else {
      obj[key] = value;
    }
  });
  
  return obj;
} 