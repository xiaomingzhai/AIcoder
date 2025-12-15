'use client'

import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface AIAgent {
  agent_id: string
  name: string
  role: string
  modality: string
  prompt_template: string
  output_structure: any
}

interface AgentFormData {
  name: string
  role: string
  modality: string
  prompt_template: string
  output_structure: any
}

interface AgentFormProps {
  projectId: string
  agent?: AIAgent
  onSuccess: () => void
  onCancel: () => void
}

export function AgentForm({ projectId, agent, onSuccess, onCancel }: AgentFormProps) {
  const { register, handleSubmit, setValue, watch, formState: { errors, isSubmitting } } = useForm<AgentFormData>({
    defaultValues: {
      name: '',
      role: 'primary_coder',
      modality: 'both',
      prompt_template: `You are a {agent_role} analyzing the following content.

Coding Scheme:
{coding_scheme_json}

Code Definitions:
{code_definitions}

Content to analyze:
{data_item_content}

Please analyze the content and assign appropriate codes. For each code assigned, provide:
- code: The code name
- confidence: A confidence score between 0.0 and 1.0
- spans: For text, provide character spans [[start, end], ...]
- regions: For images, provide region coordinates
- note: A brief rationale

Return your response as JSON in this format:
{
  "codes": [
    {
      "code": "code_name",
      "confidence": 0.85,
      "spans": [],
      "regions": [],
      "note": "Rationale here"
    }
  ]
}`,
      output_structure: {
        type: "object",
        properties: {
          codes: {
            type: "array",
            items: {
              type: "object",
              properties: {
                code: { type: "string" },
                confidence: { type: "number", minimum: 0, maximum: 1 },
                spans: { type: "array" },
                regions: { type: "array" },
                note: { type: "string" },
              },
            },
          },
        },
      },
    },
  })

  useEffect(() => {
    if (agent) {
      setValue('name', agent.name)
      setValue('role', agent.role)
      setValue('modality', agent.modality)
      setValue('prompt_template', agent.prompt_template)
      setValue('output_structure', agent.output_structure)
    }
  }, [agent, setValue])

  const onSubmit = async (data: AgentFormData) => {
    try {
      if (agent) {
        await api.put(`/agents/${projectId}/${agent.agent_id}`, data)
        toast.success('Agent updated successfully!')
      } else {
        await api.post(`/agents/${projectId}`, data)
        toast.success('Agent created successfully!')
      }
      onSuccess()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Operation failed')
    }
  }

  const promptTemplate = watch('prompt_template')

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 overflow-y-auto">
      <div className="bg-white rounded-lg p-6 max-w-4xl w-full mx-4 my-8">
        <h3 className="text-lg font-semibold mb-4">
          {agent ? 'Edit Agent' : 'Create Agent'}
        </h3>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Agent Name *
              </label>
              <input
                {...register('name', { required: 'Name is required' })}
                type="text"
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
              {errors.name && (
                <p className="mt-1 text-sm text-red-600">{errors.name.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Role *
              </label>
              <select
                {...register('role', { required: 'Role is required' })}
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="primary_coder">Primary Coder</option>
                <option value="validation">Validation Agent</option>
                <option value="confidence_evaluator">Confidence Evaluator</option>
                <option value="refinement">Refinement Agent</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Modality *
            </label>
            <select
              {...register('modality', { required: 'Modality is required' })}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="text">Text</option>
              <option value="image">Image</option>
              <option value="both">Both</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Prompt Template *
            </label>
            <p className="text-xs text-gray-500 mb-2">
              Available variables: {'{agent_role}'}, {'{coding_scheme_json}'}, {'{code_definitions}'}, {'{data_item_content}'}
            </p>
            <textarea
              {...register('prompt_template', { required: 'Prompt template is required' })}
              rows={15}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 font-mono text-sm"
            />
            {errors.prompt_template && (
              <p className="mt-1 text-sm text-red-600">{errors.prompt_template.message}</p>
            )}
          </div>

          <div className="flex justify-end gap-2 pt-4 border-t">
            <button
              type="button"
              onClick={onCancel}
              className="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="btn-primary"
            >
              {isSubmitting ? 'Saving...' : agent ? 'Update' : 'Create'} Agent
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

