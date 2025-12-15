'use client'

import { useState } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'
import Link from 'next/link'

interface DataItem {
  item_id: string
  modality: string
  content_text?: string
  storage_url?: string
  is_gold_standard: boolean
  created_at: string
}

interface DataItemListProps {
  projectId: string
}

export function DataItemList({ projectId }: DataItemListProps) {
  const queryClient = useQueryClient()
  const [page, setPage] = useState(1)
  const [modalityFilter, setModalityFilter] = useState<string>('all')
  const [goldStandardFilter, setGoldStandardFilter] = useState<string>('all')

  const { data, isLoading } = useQuery(
    ['dataItems', projectId, page, modalityFilter, goldStandardFilter],
    async () => {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: '50',
      })
      if (modalityFilter !== 'all') {
        params.append('modality', modalityFilter)
      }
      if (goldStandardFilter !== 'all') {
        params.append('is_gold_standard', goldStandardFilter === 'yes' ? 'true' : 'false')
      }

      const response = await api.get(`/data/projects/${projectId}/data?${params}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  const handleToggleGoldStandard = async (itemId: string, currentValue: boolean) => {
    try {
      await api.patch(`/data/projects/${projectId}/data/${itemId}`, {
        is_gold_standard: !currentValue,
      })
        is_gold_standard: !currentValue,
      })
      toast.success('Gold standard status updated!')
      queryClient.invalidateQueries(['dataItems', projectId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update')
    }
  }

  if (isLoading) {
    return <div className="text-center py-8">Loading data items...</div>
  }

  const items = data?.items || []
  const pagination = data?.pagination || { total: 0, total_pages: 1 }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Data Items</h2>
        <div className="flex gap-2">
          <select
            value={modalityFilter}
            onChange={(e) => {
              setModalityFilter(e.target.value)
              setPage(1)
            }}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm"
          >
            <option value="all">All Modalities</option>
            <option value="text">Text</option>
            <option value="image">Image</option>
          </select>
          <select
            value={goldStandardFilter}
            onChange={(e) => {
              setGoldStandardFilter(e.target.value)
              setPage(1)
            }}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm"
          >
            <option value="all">All Items</option>
            <option value="yes">Gold Standard</option>
            <option value="no">Not Gold Standard</option>
          </select>
        </div>
      </div>

      {items.length === 0 ? (
        <div className="card text-center py-8">
          <p className="text-gray-600">No data items found.</p>
        </div>
      ) : (
        <>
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
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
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
                        <button
                          onClick={() => handleToggleGoldStandard(item.item_id, item.is_gold_standard)}
                          className={`px-2 py-1 rounded text-xs ${
                            item.is_gold_standard
                              ? 'bg-yellow-100 text-yellow-800 hover:bg-yellow-200'
                              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                          }`}
                        >
                          {item.is_gold_standard ? '✓ Gold Standard' : 'Mark as Gold'}
                        </button>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <Link
                          href={`/projects/${projectId}/coding?item=${item.item_id}`}
                          className="text-blue-600 hover:text-blue-800"
                        >
                          Code
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {pagination.total_pages > 1 && (
            <div className="flex justify-center items-center gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="px-3 py-1 border border-gray-300 rounded disabled:opacity-50"
              >
                Previous
              </button>
              <span className="text-sm text-gray-600">
                Page {page} of {pagination.total_pages}
              </span>
              <button
                onClick={() => setPage(p => Math.min(pagination.total_pages, p + 1))}
                disabled={page === pagination.total_pages}
                className="px-3 py-1 border border-gray-300 rounded disabled:opacity-50"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}

