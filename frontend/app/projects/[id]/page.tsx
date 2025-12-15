'use client'

import { useEffect, useState } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { useAuthStore } from '@/store/auth'
import { AppLayout } from '@/components/layout/AppLayout'
import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import Link from 'next/link'
import { DataUpload } from '@/components/data/DataUpload'
import { SchemeEditor } from '@/components/schemes/SchemeEditor'
import { AgentList } from '@/components/agents/AgentList'
import { EvaluationDashboard } from '@/components/evaluation/EvaluationDashboard'
import { AICodingTrigger } from '@/components/agents/AICodingTrigger'
import { PipelineDesigner } from '@/components/agents/PipelineDesigner'
import { ChatbotPanel } from '@/components/chatbot/ChatbotPanel'
import { CoderAssignment } from '@/components/projects/CoderAssignment'
import { DataItemList } from '@/components/data/DataItemList'
import { ExportInterface } from '@/components/export/ExportInterface'

interface Project {
  project_id: string
  name: string
  description?: string
  status: string
  metadata: any
  created_at: string
  updated_at: string
}

export default function ProjectDetailPage() {
  const router = useRouter()
  const params = useParams()
  const projectId = params.id as string
  const { isAuthenticated } = useAuthStore()
  const [activeTab, setActiveTab] = useState('overview')
  const [showChatbot, setShowChatbot] = useState(false)

  const { data: project, isLoading } = useQuery<Project>(
    ['project', projectId],
    async () => {
      const response = await api.get(`/projects/${projectId}`)
      return response.data
    },
    {
      enabled: isAuthenticated && !!projectId,
    }
  )

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, router])

  if (!isAuthenticated) {
    return null
  }

  if (isLoading) {
    return (
      <AppLayout>
        <div className="text-center py-8">Loading project...</div>
      </AppLayout>
    )
  }

  if (!project) {
    return (
      <AppLayout>
        <div className="text-center py-8">Project not found</div>
      </AppLayout>
    )
  }

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'data', label: 'Data' },
    { id: 'schemes', label: 'Coding Schemes' },
    { id: 'agents', label: 'AI Agents' },
    { id: 'coding', label: 'Coding' },
    { id: 'evaluation', label: 'Evaluation' },
    { id: 'export', label: 'Export' },
  ]

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <Link href="/dashboard" className="text-blue-600 hover:text-blue-500 mb-2 inline-block">
              ← Back to Projects
            </Link>
            <h1 className="text-3xl font-bold">{project.name}</h1>
            {project.description && (
              <p className="text-gray-600 mt-2">{project.description}</p>
            )}
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => setShowChatbot(!showChatbot)}
              className="px-3 py-1 bg-blue-600 text-white rounded-md text-sm hover:bg-blue-700"
            >
              {showChatbot ? 'Hide' : 'Show'} Assistant
            </button>
            <span className={`px-3 py-1 rounded-full text-sm ${
              project.status === 'active' ? 'bg-green-100 text-green-800' :
              project.status === 'draft' ? 'bg-yellow-100 text-yellow-800' :
              'bg-gray-100 text-gray-800'
            }`}>
              {project.status}
            </span>
          </div>
        </div>

        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="grid grid-cols-12 gap-6 mt-6">
          <div className={showChatbot ? 'col-span-9' : 'col-span-12'}>
            {activeTab === 'overview' && (
            <div className="space-y-6">
              <div className="card">
                <h2 className="text-xl font-semibold mb-4">Project Overview</h2>
                <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Status</dt>
                    <dd className="mt-1 text-sm text-gray-900">{project.status}</dd>
                  </div>
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Created</dt>
                    <dd className="mt-1 text-sm text-gray-900">
                      {new Date(project.created_at).toLocaleDateString()}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Last Updated</dt>
                    <dd className="mt-1 text-sm text-gray-900">
                      {new Date(project.updated_at).toLocaleDateString()}
                    </dd>
                  </div>
                </dl>
              </div>
              <CoderAssignment projectId={projectId} />
            </div>
          )}

          {activeTab === 'data' && (
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Data Items</h2>
              <p className="text-gray-600">Data upload interface coming soon...</p>
            </div>
          )}

          {activeTab === 'schemes' && (
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Coding Schemes</h2>
              <p className="text-gray-600">Coding scheme editor coming soon...</p>
            </div>
          )}

          {activeTab === 'agents' && (
            <div className="space-y-6">
              <AICodingTrigger projectId={projectId} />
              <PipelineDesigner projectId={projectId} />
              <AgentList projectId={projectId} />
            </div>
          )}

          {activeTab === 'coding' && (
            <div>
              <Link href={`/projects/${projectId}/coding`} className="btn-primary">
                Open Coding Work Queue
              </Link>
            </div>
          )}

          {activeTab === 'evaluation' && (
            <div>
              <EvaluationDashboard projectId={projectId} />
            </div>
          )}

          {activeTab === 'export' && (
            <div>
              <ExportInterface projectId={projectId} />
            </div>
          )}
        </div>

          {showChatbot && (
            <div className="col-span-3">
              <div className="sticky top-4" style={{ height: 'calc(100vh - 8rem)' }}>
                <ChatbotPanel
                  projectId={projectId}
                  context={{ page: activeTab }}
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  )
}

