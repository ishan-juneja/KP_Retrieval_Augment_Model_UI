/**
 * Core TypeScript types for the KP RAG Dashboard
 * These types match the existing CSV schema and API responses
 */

// ==================== Query Analysis Types ====================

export interface QueryAnalysisResult {
  id?: string;
  query_id: string;
  user_query: string;
  top_score: number;
  avg_score: number;
  top_match_article_id: string;
  top_match_segment_type: string;
  retrieved_segments: RetrievedSegment[];
  retrieved_article_ids: string[];
  matched_score_threshold: boolean;
  answer_provided: boolean;
  llm_answer: string;
  query_quality: QueryQuality;
  query_diagnosis: QueryDiagnosis;
  answer_score: number;
  answer_label: AnswerLabel;
  kb_recommendation: string;
  created_at?: string;
}

export interface RetrievedSegment {
  segment: string;
  score: number;
  article_id?: string;
  chunk_index?: number;
}

export type QueryQuality = 
  | 'general_conversation'
  | 'vague_query' 
  | 'unstructured_query'
  | 'well_structured_query';

export type QueryDiagnosis = 
  | 'resolved'
  | 'unclear_query'
  | 'kb_missing'
  | 'both_possible'
  | 'hallucination'
  | 'uncertain';

export type AnswerLabel = 'YES' | 'PARTIAL' | 'NO';

// ==================== Chat Types ====================

export interface ChatSession {
  id: string;
  session_name?: string;
  user_id?: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant';
  content: string;
  associated_article_id?: string;
  associated_article_title?: string;
  retrieval_context?: string;
  context_score?: number;
  tokens_used?: number;
  created_at: string;
}

export interface ChatRequest {
  query: string;
  session_id?: string;
  chat_history?: ChatMessage[];
  top_k?: number;
  namespace?: string;
  model?: string;
}

export interface ChatResponse {
  answer: string;
  context: string;
  session_id: string;
  message_id: string;
  query_analysis?: QueryAnalysisResult;
  processing_time_ms?: number;
}

// ==================== Article Types ====================

export interface Article {
  id: string;
  title: string;
  keywords?: string;
  functional_area?: string;
  functional_subject?: string;
  last_embedded_at?: string;
  total_queries?: number;
  avg_performance_score?: number;
  created_at?: string;
  updated_at?: string;
}

export interface ArticleMetrics {
  id: string;
  article_id: string;
  date: string;
  query_count: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_count: number;
  resolution_rate: number;
}

export interface ArticleInsights {
  article: Article;
  total_queries: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_percentage: number;
  diagnosis_distribution: Record<QueryDiagnosis, number>;
  quality_distribution: Record<QueryQuality, number>;
  recent_queries: QueryAnalysisResult[];
  recommendations: string[];
}

// ==================== Batch Processing Types ====================

export interface BatchJob {
  id: string;
  user_id?: string;
  filename: string;
  status: BatchJobStatus;
  total_queries: number;
  processed_queries: number;
  results_path?: string;
  error_message?: string;
  created_at: string;
  completed_at?: string;
  progress_percentage?: number;
}

export type BatchJobStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';

export interface BatchUploadRequest {
  filename: string;
  file_content: string; // Base64 encoded CSV content
  namespace?: string;
  top_k?: number;
}

export interface BatchResults {
  job: BatchJob;
  results: QueryAnalysisResult[];
  summary: BatchSummary;
}

export interface BatchSummary {
  total_processed: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_count: number;
  resolved_percentage: number;
  high_score_count: number;
  low_score_count: number;
  diagnosis_distribution: Record<QueryDiagnosis, number>;
  quality_distribution: Record<QueryQuality, number>;
}

// ==================== Diagnostics Types ====================

export interface DiagnosticTestCase {
  id: string;
  article_id: string;
  test_query: string;
  expected_outcome?: QueryDiagnosis;
  description?: string;
  is_edge_case: boolean;
  created_at: string;
}

export interface DiagnosticTestRun {
  id: string;
  article_id: string;
  test_cases: DiagnosticTestCase[];
  results: DiagnosticTestResult[];
  summary: DiagnosticSummary;
  created_at: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
}

export interface DiagnosticTestResult {
  test_case_id: string;
  query_result: QueryAnalysisResult;
  passed: boolean;
  notes?: string;
}

export interface DiagnosticSummary {
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  pass_rate: number;
  avg_performance_score: number;
  improvement_areas: string[];
}

// ==================== Analytics/Dashboard Types ====================

export interface DashboardKPIs {
  total_queries: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_percentage: number;
  avg_processing_time_ms: number;
  total_tokens_used: number;
  threshold_met_percentage: number;
  answer_provided_percentage: number;
  period_comparison?: {
    queries_change: number;
    score_change: number;
    resolution_change: number;
  };
}

export interface ChartData {
  score_distribution: ScoreDistribution[];
  diagnosis_distribution: DiagnosisDistribution[];
  time_series: TimeSeriesData[];
  article_performance: ArticlePerformanceData[];
}

export interface ScoreDistribution {
  score_range: string;
  count: number;
  percentage: number;
}

export interface DiagnosisDistribution {
  diagnosis: QueryDiagnosis;
  count: number;
  percentage: number;
  color: string;
}

export interface TimeSeriesData {
  date: string;
  query_count: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_count: number;
}

export interface ArticlePerformanceData {
  article_id: string;
  article_title: string;
  query_count: number;
  avg_top_score: number;
  avg_answer_score: number;
  resolved_rate: number;
}

// ==================== API Response Types ====================

export interface APIResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
  pagination?: PaginationInfo;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface PaginationInfo {
  page: number;
  page_size: number;
  total_pages: number;
  total_items: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface FilterParams {
  diagnosis?: QueryDiagnosis[];
  query_quality?: QueryQuality[];
  answer_label?: AnswerLabel[];
  article_ids?: string[];
  min_top_score?: number;
  max_top_score?: number;
  min_answer_score?: number;
  max_answer_score?: number;
  date_from?: string;
  date_to?: string;
  search_query?: string;
  page?: number;
  page_size?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

// ==================== UI State Types ====================

export interface UIState {
  activeTab: string;
  sidebarCollapsed: boolean;
  loading: boolean;
  error: string | null;
  selectedSession: string | null;
  filters: FilterParams;
  darkMode: boolean;
}

export interface LoadingState {
  chat: boolean;
  analysis: boolean;
  batch: boolean;
  diagnostics: boolean;
  dashboard: boolean;
}

export interface ErrorState {
  chat: string | null;
  analysis: string | null;
  batch: string | null;
  diagnostics: string | null;
  dashboard: string | null;
  global: string | null;
}

// ==================== Component Props Types ====================

export interface MetricCardProps {
  title: string;
  value: string | number;
  delta?: string | number;
  trend?: 'up' | 'down' | 'neutral';
  icon?: React.ReactNode;
  color?: 'primary' | 'secondary' | 'accent' | 'success' | 'warning' | 'error';
}

export interface StatusBadgeProps {
  status: QueryDiagnosis | QueryQuality | AnswerLabel | BatchJobStatus;
  size?: 'sm' | 'md' | 'lg';
}

export interface TabConfig {
  id: string;
  label: string;
  icon?: React.ReactNode;
  badge?: string | number;
  disabled?: boolean;
}

// ==================== Utility Types ====================

export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P];
};

export type RequiredFields<T, K extends keyof T> = T & Required<Pick<T, K>>;

export type OptionalFields<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;

// ==================== Constants ====================

export const QUERY_QUALITIES: QueryQuality[] = [
  'general_conversation',
  'vague_query',
  'unstructured_query',
  'well_structured_query'
];

export const QUERY_DIAGNOSES: QueryDiagnosis[] = [
  'resolved',
  'unclear_query',
  'kb_missing',
  'both_possible',
  'hallucination',
  'uncertain'
];

export const ANSWER_LABELS: AnswerLabel[] = ['YES', 'PARTIAL', 'NO'];

export const BATCH_JOB_STATUSES: BatchJobStatus[] = [
  'pending',
  'processing',
  'completed',
  'failed',
  'cancelled'
]; 