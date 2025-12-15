'use client'

import { useState } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'
import { AgentForm } from './AgentForm'

interface AIAgent {
  agent_id: string
  name: string
  role: string
  modality: string
  prompt_template: string
  output_structure: any
  created_at: string
}

interface AgentListProps {
  projectId: string
}

export function AgentList({ projectId }: AgentListProps) {
  const queryClient = useQueryClient()
  const [editingAgent, setEditingAgent] = useState<AIAgent | null>(null)
  const [showForm, setShowForm] = useState(false)

  const { data: agents, isLoading } = useQuery<AIAgent[]>(
    ['agents', projectId],
    async () => {
      const response = await api.get(`/agents/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  const handleDelete = async (agentId: string) => {
    if (!confirm('Are you sure you want to delete this agent?')) return

    try {
      await api.delete(`/agents/${projectId}/${agentId}`)
      toast.success('Agent deleted successfully')
      queryClient.invalidateQueries(['agents', projectId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete agent')
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading agents...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">AI Agents</h2>
        <button onClick={() => setShowForm(true)} className="btn-primary text-sm">
          + Create Agent
        </button>
      </div>

      {agents && agents.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          No agents configured. Create your first agent to get started.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {agents?.map((agent) => (
            <div key={agent.agent_id} className="card">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold">{agent.name}</h3>
                  <p className="text-sm text-gray-600 mt-1">
                    Role: <span className="font-medium">{agent.role}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    Modality: <span className="font-medium">{agent.modality}</span>
                  </p>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => {
                      setEditingAgent(agent)
                      setShowForm(true)
                    }}
                    className="text-sm text-blue-600 hover:text-blue-800"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => handleDelete(agent.agent_id)}
                    className="text-sm text-red-600 hover:text-red-800"
                  >
                    Delete
                  </button>
                </div>
              </div>
              <div className="mt-4">
                <p className="text-xs text-gray-500">Prompt Preview:</p>
                <p className="text-sm text-gray-700 mt-1 line-clamp-3">
                  {agent.prompt_template.substring(0, 150)}...
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      {showForm && (
        <AgentForm
          projectId={projectId}
          agent={editingAgent || undefined}
          onSuccess={() => {
            setShowForm(false)
            setEditingAgent(null)
            queryClient.invalidateQueries(['agents', projectId])
          }}
          onCancel={() => {
            setShowForm(false)
            setEditingAgent(null)
          }}
        />
      )}
    </div>
  )
}

