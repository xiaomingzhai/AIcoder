'use client'

import { useState } from 'react'
import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface ExportInterfaceProps {
  projectId: string
}

export function ExportInterface({ projectId }: ExportInterfaceProps) {
  const [format, setFormat] = useState('csv')
  const [includeCodes, setIncludeCodes] = useState(true)
  const [includeMetrics, setIncludeMetrics] = useState(false)
  const [isExporting, setIsExporting] = useState(false)

  const { data: exportData, refetch } = useQuery(
    ['export', projectId, format, includeCodes, includeMetrics],
    async () => {
      const params = new URLSearchParams({
        format,
        include_codes: includeCodes.toString(),
        include_metrics: includeMetrics.toString(),
      })
      const response = await api.get(`/export/${projectId}/data?${params}`)
      return response.data
    },
    {
      enabled: false, // Only fetch when explicitly requested
    }
  )

  const handleExport = async () => {
    setIsExporting(true)
    try {
      await refetch()
      if (exportData?.download_url) {
        window.open(exportData.download_url, '_blank')
        toast.success('Export ready! Download started.')
      } else {
        toast.info('Export is being prepared. Please check back in a moment.')
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Export failed')
    } finally {
      setIsExporting(false)
    }
  }

  return (
    <div className="card">
      <h2 className="text-xl font-semibold mb-4">Export Data</h2>
      <p className="text-gray-600 mb-6">
        Export your project data, coding results, and evaluation metrics.
      </p>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Export Format
          </label>
          <select
            value={format}
            onChange={(e) => setFormat(e.target.value)}
            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="csv">CSV</option>
            <option value="xlsx">Excel (XLSX)</option>
            <option value="json">JSON</option>
          </select>
        </div>

        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={includeCodes}
              onChange={(e) => setIncludeCodes(e.target.checked)}
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-700">Include coding results</span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={includeMetrics}
              onChange={(e) => setIncludeMetrics(e.target.checked)}
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-700">Include evaluation metrics</span>
          </label>
        </div>

        <div className="pt-4 border-t">
          <button
            onClick={handleExport}
            disabled={isExporting}
            className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isExporting ? 'Preparing Export...' : 'Generate Export'}
          </button>
        </div>

        {exportData?.download_url && (
          <div className="mt-4 p-3 bg-green-50 rounded-md">
            <p className="text-sm text-green-800 mb-2">Export ready!</p>
            <a
              href={exportData.download_url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-green-700 underline"
            >
              Download {format.toUpperCase()} file
            </a>
            {exportData.expires_at && (
              <p className="text-xs text-green-600 mt-1">
                Expires: {new Date(exportData.expires_at).toLocaleString()}
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

