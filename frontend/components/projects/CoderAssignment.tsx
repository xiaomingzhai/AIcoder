'use client'

import { useState } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface User {
  user_id: string
  email: string
  name?: string
}

interface ProjectCoder {
  project_coder_id: string
  user_id: string
  role: string
  user?: User
}

interface CoderAssignmentProps {
  projectId: string
}

export function CoderAssignment({ projectId }: CoderAssignmentProps) {
  const queryClient = useQueryClient()
  const [email, setEmail] = useState('')
  const [role, setRole] = useState('coder')
  const [isAdding, setIsAdding] = useState(false)

  const { data: coders, isLoading } = useQuery<ProjectCoder[]>(
    ['projectCoders', projectId],
    async () => {
      try {
        const response = await api.get(`/projects/${projectId}/coders`)
        return response.data
      } catch {
        return []
      }
    },
    { enabled: !!projectId }
  )

  const handleAddCoder = async () => {
    if (!email.trim()) {
      toast.error('Please enter an email address')
      return
    }

    setIsAdding(true)
    try {
      // Note: This endpoint would need to be added to the backend
      await api.post(`/projects/${projectId}/coders`, {
        email: email.trim(),
        role: role,
      })
      toast.success('Coder assigned successfully!')
      queryClient.invalidateQueries(['projectCoders', projectId])
      setEmail('')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to assign coder')
    } finally {
      setIsAdding(false)
    }
  }

  const handleRemoveCoder = async (coderId: string) => {
    if (!confirm('Are you sure you want to remove this coder from the project?')) return

    try {
      await api.delete(`/projects/${projectId}/coders/${coderId}`)
      toast.success('Coder removed successfully!')
      queryClient.invalidateQueries(['projectCoders', projectId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to remove coder')
    }
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Assigned Coders</h3>

      <div className="mb-4 space-y-2">
        <div className="flex gap-2">
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter email address"
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
          <select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="coder">Coder</option>
            <option value="admin">Admin</option>
          </select>
          <button
            onClick={handleAddCoder}
            disabled={isAdding || !email.trim()}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isAdding ? 'Adding...' : 'Add'}
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-4">Loading coders...</div>
      ) : coders && coders.length === 0 ? (
        <p className="text-gray-600 text-sm">No coders assigned yet.</p>
      ) : (
        <div className="space-y-2">
          {coders?.map((coder) => (
            <div
              key={coder.project_coder_id}
              className="p-3 bg-gray-50 rounded-lg flex justify-between items-center"
            >
              <div>
                <div className="font-medium">
                  {coder.user?.name || coder.user?.email || 'Unknown User'}
                </div>
                <div className="text-sm text-gray-600">
                  {coder.user?.email} • Role: {coder.role}
                </div>
              </div>
              <button
                onClick={() => handleRemoveCoder(coder.project_coder_id)}
                className="text-red-600 hover:text-red-800 text-sm"
              >
                Remove
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

