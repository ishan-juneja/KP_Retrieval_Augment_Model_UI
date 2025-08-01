import { ArrowLeft } from 'lucide-react'
import Link from 'next/link'

export default function EnhancedAnalyticsLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div>
      {/* Navigation Bar */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-3">
          <div className="flex items-center gap-4">
            <Link 
              href="/analytics" 
              className="flex items-center gap-2 text-gray-600 hover:text-gray-900 transition-colors"
            >
              <ArrowLeft className="h-4 w-4" />
              Back to Analytics
            </Link>
            <div className="h-4 w-px bg-gray-300"></div>
            <span className="text-sm text-gray-500">Enhanced Analytics Dashboard</span>
          </div>
        </div>
      </div>
      {children}
    </div>
  )
} 