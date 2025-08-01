'use client'

import { useState, useEffect } from 'react'

export default function TestAPIPage() {
  const [status, setStatus] = useState<string>('Testing...')
  const [articles, setArticles] = useState<any[]>([])

  useEffect(() => {
    testAPI()
  }, [])

  async function testAPI() {
    try {
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      console.log('API Base URL:', API_BASE_URL)
      
      // Test health endpoint
      const healthResponse = await fetch(`${API_BASE_URL}/health`)
      if (!healthResponse.ok) {
        throw new Error(`Health check failed: ${healthResponse.status}`)
      }
      const healthData = await healthResponse.json()
      console.log('Health check:', healthData)
      
      // Test articles endpoint
      const articlesResponse = await fetch(`${API_BASE_URL}/api/v1/articles/`)
      if (!articlesResponse.ok) {
        throw new Error(`Articles API failed: ${articlesResponse.status}`)
      }
      const articlesData = await articlesResponse.json()
      console.log('Articles data:', articlesData)
      
      setArticles(articlesData.slice(0, 5)) // Show first 5 articles
      setStatus('✅ API connection successful!')
      
    } catch (error) {
      console.error('API test failed:', error)
      setStatus(`❌ API test failed: ${error instanceof Error ? error.message : 'Unknown error'}`)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">API Connection Test</h1>
        
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Status</h2>
          <p className="text-lg">{status}</p>
        </div>
        
        {articles.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">Sample Articles (First 5)</h2>
            <div className="space-y-4">
              {articles.map((article, index) => (
                <div key={index} className="border-b pb-4 last:border-b-0">
                  <h3 className="font-medium">{article.title}</h3>
                  <p className="text-sm text-gray-600">ID: {article.id}</p>
                </div>
              ))}
            </div>
          </div>
        )}
        
        <div className="bg-white rounded-lg shadow p-6 mt-6">
          <h2 className="text-xl font-semibold mb-4">Environment Variables</h2>
          <p><strong>NEXT_PUBLIC_API_URL:</strong> {process.env.NEXT_PUBLIC_API_URL || 'Not set'}</p>
          <p><strong>Fallback URL:</strong> http://localhost:8000</p>
        </div>
      </div>
    </div>
  )
} 