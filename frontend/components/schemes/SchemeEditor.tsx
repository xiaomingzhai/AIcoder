'use client'

import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'
import { useQuery, useQueryClient } from 'react-query'

interface CodeDefinition {
  name: string
  modality: string
  description?: string
  examples: any[]
}

interface SchemeForm {
  name: string
  hierarchy_json: any
  code_definitions: CodeDefinition[]
}

interface SchemeEditorProps {
  projectId: string
}

export function SchemeEditor({ projectId }: SchemeEditorProps) {
  const queryClient = useQueryClient()
  const [editingCode, setEditingCode] = useState<CodeDefinition | null>(null)
  
  const { data: scheme, isLoading } = useQuery(
    ['scheme', projectId],
    async () => {
      try {
        const response = await api.get(`/schemes/${projectId}`)
        return response.data
      } catch (error: any) {
        if (error.response?.status === 404) {
          return null
        }
        throw error
      }
    },
    { enabled: !!projectId }
  )

  const { register, handleSubmit, setValue, watch, formState: { errors, isSubmitting } } = useForm<SchemeForm>({
    defaultValues: {
      name: '',
      hierarchy_json: { codes: [] },
      code_definitions: [],
    },
  })

  useEffect(() => {
    if (scheme) {
      setValue('name', scheme.name)
      setValue('hierarchy_json', scheme.hierarchy_json)
      setValue('code_definitions', scheme.code_definitions || [])
    }
  }, [scheme, setValue])

  const codeDefinitions = watch('code_definitions') || []

  const addCode = () => {
    const newCode: CodeDefinition = {
      name: '',
      modality: 'both',
      description: '',
      examples: [],
    }
    setEditingCode(newCode)
  }

  const saveCode = (code: CodeDefinition) => {
    const current = watch('code_definitions') || []
    if (editingCode && current.some(c => c.name === editingCode.name && c.name !== code.name)) {
      // Update existing
      const updated = current.map(c => c.name === editingCode.name ? code : c)
      setValue('code_definitions', updated)
    } else {
      // Add new
      setValue('code_definitions', [...current, code])
    }
    setEditingCode(null)
  }

  const deleteCode = (codeName: string) => {
    const current = watch('code_definitions') || []
    setValue('code_definitions', current.filter(c => c.name !== codeName))
  }

  const onSubmit = async (data: SchemeForm) => {
    try {
      await api.post(`/schemes/${projectId}`, data)
      toast.success('Coding scheme saved successfully!')
      queryClient.invalidateQueries(['scheme', projectId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to save scheme')
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading scheme...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Coding Scheme</h2>
        <button onClick={addCode} className="btn-primary text-sm">
          + Add Code
        </button>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Scheme Name *
          </label>
          <input
            {...register('name', { required: 'Scheme name is required' })}
            type="text"
            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
          {errors.name && (
            <p className="mt-1 text-sm text-red-600">{errors.name.message}</p>
          )}
        </div>

        <div>
          <h3 className="text-lg font-medium mb-4">Code Definitions</h3>
          {codeDefinitions.length === 0 ? (
            <p className="text-gray-500 text-sm">No codes defined. Click "Add Code" to get started.</p>
          ) : (
            <div className="space-y-3">
              {codeDefinitions.map((code, idx) => (
                <div key={idx} className="card p-4">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h4 className="font-semibold">{code.name}</h4>
                      <p className="text-sm text-gray-600 mt-1">{code.description || 'No description'}</p>
                      <span className="inline-block mt-2 px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
                        {code.modality}
                      </span>
                    </div>
                    <div className="flex gap-2">
                      <button
                        type="button"
                        onClick={() => setEditingCode(code)}
                        className="text-sm text-blue-600 hover:text-blue-800"
                      >
                        Edit
                      </button>
                      <button
                        type="button"
                        onClick={() => deleteCode(code.name)}
                        className="text-sm text-red-600 hover:text-red-800"
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="flex justify-end gap-2">
          <button
            type="submit"
            disabled={isSubmitting}
            className="btn-primary"
          >
            {isSubmitting ? 'Saving...' : 'Save Scheme'}
          </button>
        </div>
      </form>

      {editingCode && (
        <CodeEditModal
          code={editingCode}
          onSave={saveCode}
          onCancel={() => setEditingCode(null)}
        />
      )}
    </div>
  )
}

interface CodeEditModalProps {
  code: CodeDefinition
  onSave: (code: CodeDefinition) => void
  onCancel: () => void
}

function CodeEditModal({ code, onSave, onCancel }: CodeEditModalProps) {
  const [formData, setFormData] = useState<CodeDefinition>(code)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!formData.name.trim()) {
      alert('Code name is required')
      return
    }
    onSave(formData)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
        <h3 className="text-lg font-semibold mb-4">
          {code.name ? 'Edit Code' : 'Add Code'}
        </h3>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Code Name *
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Modality *
            </label>
            <select
              value={formData.modality}
              onChange={(e) => setFormData({ ...formData, modality: e.target.value })}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="text">Text</option>
              <option value="image">Image</option>
              <option value="both">Both</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Description
            </label>
            <textarea
              value={formData.description || ''}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={3}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          <div className="flex justify-end gap-2 pt-4">
            <button
              type="button"
              onClick={onCancel}
              className="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
            >
              Save
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

