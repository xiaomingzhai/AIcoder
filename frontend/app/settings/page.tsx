'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/store/auth'
import { AppLayout } from '@/components/layout/AppLayout'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'
import { useForm } from 'react-hook-form'
import { useState } from 'react'

interface APIKey {
  key_id: string
  provider: string
  created_at: string
  last_validated: string | null
  status: string
}

export default function SettingsPage() {
  const router = useRouter()
  const { isAuthenticated } = useAuthStore()
  const queryClient = useQueryClient()
  const [showKeyForm, setShowKeyForm] = useState(false)

  const { data: keys, isLoading } = useQuery<{ keys: APIKey[] }>(
    'apiKeys',
    async () => {
      const response = await api.get('/keys')
      return response.data
    },
    { enabled: isAuthenticated }
  )

  const { register, handleSubmit, formState: { errors, isSubmitting }, reset } = useForm<{
    provider: string
    api_key: string
    test_connection: boolean
  }>({
    defaultValues: {
      provider: 'openai',
      test_connection: true,
    },
  })

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, router])

  const onSubmit = async (data: { provider: string; api_key: string; test_connection: boolean }) => {
    try {
      await api.post('/keys', data)
      toast.success('API key saved and validated successfully!')
      queryClient.invalidateQueries('apiKeys')
      setShowKeyForm(false)
      reset()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to save API key')
    }
  }

  if (!isAuthenticated) {
    return null
  }

  return (
    <AppLayout>
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-3xl font-bold">Settings</h1>

        <div className="card">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold">API Keys</h2>
            <button
              onClick={() => setShowKeyForm(!showKeyForm)}
              className="btn-primary text-sm"
            >
              {showKeyForm ? 'Cancel' : '+ Add API Key'}
            </button>
          </div>

          {showKeyForm && (
            <form onSubmit={handleSubmit(onSubmit)} className="mb-6 p-4 bg-gray-50 rounded-lg space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Provider *
                </label>
                <select
                  {...register('provider', { required: 'Provider is required' })}
                  className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="openai">OpenAI</option>
                  <option value="anthropic">Anthropic (Claude)</option>
                  <option value="google">Google (Gemini)</option>
                </select>
                {errors.provider && (
                  <p className="mt-1 text-sm text-red-600">{errors.provider.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  API Key *
                </label>
                <input
                  {...register('api_key', { required: 'API key is required' })}
                  type="password"
                  className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  placeholder="sk-..."
                />
                {errors.api_key && (
                  <p className="mt-1 text-sm text-red-600">{errors.api_key.message}</p>
                )}
              </div>

              <div className="flex items-center">
                <input
                  {...register('test_connection')}
                  type="checkbox"
                  className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                />
                <label className="ml-2 text-sm text-gray-700">
                  Test connection before saving
                </label>
              </div>

              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setShowKeyForm(false)
                    reset()
                  }}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="btn-primary"
                >
                  {isSubmitting ? 'Saving...' : 'Save Key'}
                </button>
              </div>
            </form>
          )}

          {isLoading ? (
            <div className="text-center py-4">Loading API keys...</div>
          ) : keys?.keys.length === 0 ? (
            <p className="text-gray-600 text-sm">No API keys configured. Add one to enable AI coding features.</p>
          ) : (
            <div className="space-y-3">
              {keys?.keys.map((key) => (
                <div key={key.key_id} className="p-4 bg-gray-50 rounded-lg flex justify-between items-center">
                  <div>
                    <div className="font-medium">{key.provider}</div>
                    <div className="text-sm text-gray-600">
                      Created: {new Date(key.created_at).toLocaleDateString()}
                      {key.last_validated && (
                        <> • Last validated: {new Date(key.last_validated).toLocaleDateString()}</>
                      )}
                    </div>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs ${
                    key.status === 'active' ? 'bg-green-100 text-green-800' :
                    key.status === 'invalid' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {key.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  )
}

