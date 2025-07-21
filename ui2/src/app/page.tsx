/**
 * Main Dashboard Page
 * Entry point for the KP RAG Dashboard application
 */

import Link from 'next/link'
import { MessageSquare, BarChart3, FileText, TestTube, Database } from 'lucide-react'
import { KPLogo } from '@/components/KPLogo'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-light_gray">

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-12">
        {/* Header Section */}
        <div className="flex items-start gap-6 mb-12">
          <div className="flex-shrink-0">
            <KPLogo width={60} height={60} />
          </div>
          <div>
            <h1 className="text-hierarchy-h1 mb-4">Knowledge Base Dashboard</h1>
            <p className="text-hierarchy-body text-text-secondary max-w-3xl">
              Advanced AI-powered knowledge retrieval and analysis platform for Kaiser Permanente's internal documentation and policies.
            </p>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {/* Chat Playground */}
          <Link href="/chat" className="group">
            <div className="card-base card-hover card-interactive">
              <div className="flex items-center gap-4 mb-4">
                <div className="p-3 bg-secondary-100 rounded-lg">
                  <MessageSquare className="h-6 w-6 text-secondary" />
                </div>
                <h3 className="text-hierarchy-h3">Chat Playground</h3>
              </div>
              <p className="text-hierarchy-caption mb-4">
                Interactive query testing with real-time analysis and session management
              </p>
              <div className="text-secondary font-medium group-hover:text-primary transition-colors">
                Start Chatting →
              </div>
            </div>
          </Link>

          {/* Analytics Dashboard */}
          <Link href="/analytics" className="group">
            <div className="card-base card-hover card-interactive">
              <div className="flex items-center gap-4 mb-4">
                <div className="p-3 bg-accent-100 rounded-lg">
                  <BarChart3 className="h-6 w-6 text-accent-600" />
                </div>
                <h3 className="text-hierarchy-h3">Analytics Dashboard</h3>
              </div>
              <p className="text-hierarchy-caption mb-4">
                Visual insights and performance metrics with interactive charts
              </p>
              <div className="text-secondary font-medium group-hover:text-primary transition-colors">
                View Analytics →
              </div>
            </div>
          </Link>

          {/* Article Management */}
          <Link href="/articles" className="group">
            <div className="card-base card-hover card-interactive">
              <div className="flex items-center gap-4 mb-4">
                <div className="p-3 bg-green-100 rounded-lg">
                  <FileText className="h-6 w-6 text-green-600" />
                </div>
                <h3 className="text-hierarchy-h3">Article Insights</h3>
              </div>
              <p className="text-hierarchy-caption mb-4">
                Deep dive into specific knowledge articles and performance analysis
              </p>
              <div className="text-secondary font-medium group-hover:text-primary transition-colors">
                Browse Articles →
              </div>
            </div>
          </Link>
        </div>

        {/* Quick Stats */}
        <div className="mt-16 grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="card-base text-center">
            <div className="text-3xl font-bold text-primary mb-2">2,450</div>
            <div className="text-hierarchy-caption">Knowledge Articles</div>
            <div className="text-xs text-green-600 mt-1">+12 this week</div>
          </div>
          
          <div className="card-base text-center">
            <div className="text-3xl font-bold text-primary mb-2">0.87</div>
            <div className="text-hierarchy-caption">Avg Response Score</div>
            <div className="text-xs text-green-600 mt-1">+0.03</div>
          </div>
          
          <div className="card-base text-center">
            <div className="text-3xl font-bold text-primary mb-2">15,230</div>
            <div className="text-hierarchy-caption">Queries Processed</div>
            <div className="text-xs text-green-600 mt-1">+89 today</div>
          </div>
          
          <div className="card-base text-center">
            <div className="text-3xl font-bold text-primary mb-2">94.2%</div>
            <div className="text-hierarchy-caption">System Uptime</div>
            <div className="text-xs text-green-600 mt-1">Last 30 days</div>
          </div>
        </div>

        {/* System Status */}
        <div className="mt-16">
          <h3 className="text-hierarchy-h3 mb-6">System Status</h3>
          <div className="card-base">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div className="flex items-center justify-between">
                <span className="text-hierarchy-caption">Pinecone Vector DB</span>
                <span className="status-resolved">Connected</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-hierarchy-caption">OpenAI API</span>
                <span className="status-resolved">Active</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-hierarchy-caption">PostgreSQL</span>
                <span className="status-resolved">Online</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-hierarchy-caption">Knowledge Index</span>
                <span className="status-unclear">Indexing</span>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
} 