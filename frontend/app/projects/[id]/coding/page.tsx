'use client'

import { useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { useAuthStore } from '@/store/auth'
import { AppLayout } from '@/components/layout/AppLayout'
import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import { TextCodingView } from '@/components/coding/TextCodingView'
import { ImageCodingView } from '@/components/coding/ImageCodingView'
import Link from 'next/link'

interface DataItem {
  item_id: string
  content_text?: string
  storage_url?: string
  modality: string
  is_gold_standard: boolean
}

export default function CodingPage() {
  const params = useParams()
  const router = useRouter()
  const projectId = params.id as string
  const { isAuthenticated } = useAuthStore()
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null)

  const { data: dataResponse, isLoading } = useQuery(
    ['dataItems', projectId],
    async () => {
      const response = await api.get(`/data/projects/${projectId}/data`)
      return response.data
    },
    { enabled: isAuthenticated && !!projectId }
  )

  if (!isAuthenticated) {
    router.push('/auth/login')
    return null
  }

  const items = dataResponse?.items || []

  if (selectedItemId) {
    const selectedItem = items.find((item: DataItem) => item.item_id === selectedItemId)
    if (!selectedItem) {
      setSelectedItemId(null)
      return null
    }

    if (selectedItem.modality === 'text') {
      return (
        <AppLayout>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <Link href={`/projects/${projectId}/coding`} className="text-blue-600 hover:text-blue-500">
                ← Back to Work Queue
              </Link>
              <span className="text-sm text-gray-600">
                Item {items.findIndex((i: DataItem) => i.item_id === selectedItemId) + 1} of {items.length}
              </span>
            </div>
            <TextCodingView itemId={selectedItemId} projectId={projectId} />
          </div>
        </AppLayout>
      )
    } else {
      return (
        <AppLayout>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <Link href={`/projects/${projectId}/coding`} className="text-blue-600 hover:text-blue-500">
                ← Back to Work Queue
              </Link>
              <span className="text-sm text-gray-600">
                Item {items.findIndex((i: DataItem) => i.item_id === selectedItemId) + 1} of {items.length}
              </span>
            </div>
            <ImageCodingView itemId={selectedItemId} projectId={projectId} />
          </div>
        </AppLayout>
      )
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold">Coding Work Queue</h1>
          <Link href={`/projects/${projectId}`} className="text-blue-600 hover:text-blue-500">
            ← Back to Project
          </Link>
        </div>

        {isLoading ? (
          <div className="text-center py-8">Loading items...</div>
        ) : items.length === 0 ? (
          <div className="card text-center py-8">
            <p className="text-gray-600">No data items available. Upload data first.</p>
          </div>
        ) : (
          <div className="card">
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      ID
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Modality
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Preview
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Gold Standard
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {items.map((item: DataItem) => (
                    <tr key={item.item_id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {item.item_id.substring(0, 8)}...
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 py-1 rounded-full text-xs ${
                          item.modality === 'text' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                        }`}>
                          {item.modality}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-500">
                        {item.modality === 'text' 
                          ? (item.content_text?.substring(0, 100) || 'No content') + '...'
                          : item.storage_url || 'No URL'
                        }
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        {item.is_gold_standard ? (
                          <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded-full text-xs">
                            Gold Standard
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <button
                          onClick={() => setSelectedItemId(item.item_id)}
                          className="text-blue-600 hover:text-blue-800"
                        >
                          Code
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}

