'use client'

import { useState } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface AIAgent {
  agent_id: string
  name: string
  role: string
}

interface AICodingTriggerProps {
  projectId: string
}

export function AICodingTrigger({ projectId }: AICodingTriggerProps) {
  const queryClient = useQueryClient()
  const [isRunning, setIsRunning] = useState(false)
  const [taskId, setTaskId] = useState<string | null>(null)

  const { data: agents } = useQuery<AIAgent[]>(
    ['agents', projectId],
    async () => {
      const response = await api.get(`/agents/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  const { data: taskStatus } = useQuery(
    ['task', taskId],
    async () => {
      if (!taskId) return null
      const response = await api.get(`/run/${projectId}/${taskId}/status`)
      return response.data
    },
    {
      enabled: !!taskId,
      refetchInterval: (data) => {
        return data?.status === 'processing' || data?.status === 'queued' ? 2000 : false
      },
    }
  )

  const handleRun = async () => {
    if (!agents || agents.length === 0) {
      toast.error('No agents configured. Please create at least one agent first.')
      return
    }

    setIsRunning(true)
    try {
      const response = await api.post(`/run/${projectId}`, {
        item_ids: null, // Process all items
        agent_ids: null, // Use pipeline
        options: {
          batch_size: 10,
          max_retries: 3,
          continue_on_error: true,
        },
      })
      setTaskId(response.data.task_id)
      toast.success('AI coding task started!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to start AI coding')
      setIsRunning(false)
    }
  }

  if (taskStatus?.status === 'completed') {
    setIsRunning(false)
    setTaskId(null)
    queryClient.invalidateQueries(['coding'])
    toast.success('AI coding completed!')
  }

  if (taskStatus?.status === 'failed') {
    setIsRunning(false)
    toast.error(`AI coding failed: ${taskStatus.error_message || 'Unknown error'}`)
    setTaskId(null)
  }

  return (
    <div className="card">
      <div className="flex justify-between items-center mb-4">
        <div>
          <h3 className="text-lg font-semibold">AI Coding Execution</h3>
          <p className="text-sm text-gray-600 mt-1">
            Run AI agents to automatically code your data items
          </p>
        </div>
        <button
          onClick={handleRun}
          disabled={isRunning || !agents || agents.length === 0}
          className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isRunning ? 'Running...' : 'Run AI Coding'}
        </button>
      </div>

      {taskStatus && (
        <div className="mt-4 p-4 bg-blue-50 rounded-md">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium">Task Status: {taskStatus.status}</span>
            {taskStatus.progress && (
              <span className="text-sm text-gray-600">
                {taskStatus.progress.percentage.toFixed(1)}%
              </span>
            )}
          </div>
          {taskStatus.progress && (
            <div className="w-full bg-gray-200 rounded-full h-2.5">
              <div
                className="bg-blue-600 h-2.5 rounded-full transition-all"
                style={{ width: `${taskStatus.progress.percentage}%` }}
              />
            </div>
          )}
          {taskStatus.progress && (
            <div className="mt-2 text-xs text-gray-600">
              Processed: {taskStatus.progress.processed} / {taskStatus.progress.total}
              {taskStatus.progress.failed > 0 && (
                <span className="text-red-600 ml-2">
                  Failed: {taskStatus.progress.failed}
                </span>
              )}
            </div>
          )}
        </div>
      )}

      {agents && agents.length > 0 && (
        <div className="mt-4">
          <p className="text-sm text-gray-600 mb-2">Available Agents:</p>
          <div className="flex flex-wrap gap-2">
            {agents.map(agent => (
              <span
                key={agent.agent_id}
                className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs"
              >
                {agent.name} ({agent.role})
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

