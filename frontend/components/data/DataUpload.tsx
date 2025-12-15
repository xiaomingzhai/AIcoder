'use client'

import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'
import { useQueryClient } from 'react-query'

interface DataUploadForm {
  column_mapping: {
    text_column?: string
    image_column?: string
    id_column?: string
    metadata_columns: string[]
  }
  options: {
    skip_duplicates: boolean
    batch_size: number
  }
}

interface DataUploadProps {
  projectId: string
  onSuccess?: () => void
}

export function DataUpload({ projectId, onSuccess }: DataUploadProps) {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<any[]>([])
  const [columns, setColumns] = useState<string[]>([])
  const [isUploading, setIsUploading] = useState(false)
  const queryClient = useQueryClient()
  
  const { register, handleSubmit, watch, setValue, formState: { errors } } = useForm<DataUploadForm>({
    defaultValues: {
      column_mapping: {
        metadata_columns: [],
      },
      options: {
        skip_duplicates: true,
        batch_size: 100,
      },
    },
  })

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (!selectedFile) return

    setFile(selectedFile)

    // Read file to get columns and preview
    if (selectedFile.name.endsWith('.csv')) {
      const text = await selectedFile.text()
      const lines = text.split('\n')
      if (lines.length > 0) {
        const headers = lines[0].split(',').map(h => h.trim())
        setColumns(headers)
        
        // Preview first 5 rows
        const previewRows = lines.slice(1, 6).map(line => {
          const values = line.split(',')
          return headers.reduce((obj, header, idx) => {
            obj[header] = values[idx]?.trim() || ''
            return obj
          }, {} as any)
        })
        setPreview(previewRows)
      }
    } else if (selectedFile.name.match(/\.(xlsx|xls)$/)) {
      // For Excel files, would need a library like xlsx
      toast.error('Excel file preview not yet implemented. Please use CSV for now.')
    }
  }

  const onSubmit = async (data: DataUploadForm) => {
    if (!file) {
      toast.error('Please select a file')
      return
    }

    setIsUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('project_id', projectId)
      formData.append('column_mapping', JSON.stringify(data.column_mapping))
      formData.append('options', JSON.stringify(data.options))

      const response = await api.post('/data/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      toast.success('File uploaded! Processing started.')
      queryClient.invalidateQueries(['project', projectId])
      onSuccess?.()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Upload failed')
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold mb-4">Upload Data</h2>
        <p className="text-gray-600 mb-4">
          Upload CSV or Excel files containing your text or image data.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select File
          </label>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={handleFileSelect}
            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
          />
          {file && (
            <p className="mt-2 text-sm text-gray-600">
              Selected: {file.name} ({(file.size / 1024).toFixed(2)} KB)
            </p>
          )}
        </div>

        {columns.length > 0 && (
          <>
            <div className="border-t pt-6">
              <h3 className="text-lg font-medium mb-4">Column Mapping</h3>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Text Column
                  </label>
                  <select
                    {...register('column_mapping.text_column')}
                    className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="">None</option>
                    {columns.map(col => (
                      <option key={col} value={col}>{col}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Image Column (URL)
                  </label>
                  <select
                    {...register('column_mapping.image_column')}
                    className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="">None</option>
                    {columns.map(col => (
                      <option key={col} value={col}>{col}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    ID Column
                  </label>
                  <select
                    {...register('column_mapping.id_column')}
                    className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="">None</option>
                    {columns.map(col => (
                      <option key={col} value={col}>{col}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Metadata Columns (optional)
                  </label>
                  <div className="space-y-2">
                    {columns.map(col => (
                      <label key={col} className="flex items-center">
                        <input
                          type="checkbox"
                          value={col}
                          {...register('column_mapping.metadata_columns')}
                          className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                        />
                        <span className="ml-2 text-sm text-gray-700">{col}</span>
                      </label>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {preview.length > 0 && (
              <div className="border-t pt-6">
                <h3 className="text-lg font-medium mb-4">Preview (First 5 rows)</h3>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        {columns.map(col => (
                          <th key={col} className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                            {col}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {preview.map((row, idx) => (
                        <tr key={idx}>
                          {columns.map(col => (
                            <td key={col} className="px-4 py-2 text-sm text-gray-900">
                              {row[col] || '-'}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="border-t pt-6">
              <h3 className="text-lg font-medium mb-4">Options</h3>
              <div className="space-y-4">
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    {...register('options.skip_duplicates')}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="ml-2 text-sm text-gray-700">Skip duplicate items</span>
                </label>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Batch Size
                  </label>
                  <input
                    type="number"
                    {...register('options.batch_size', { valueAsNumber: true })}
                    className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
              </div>
            </div>
          </>
        )}

        <div className="flex justify-end gap-2">
          <button
            type="button"
            onClick={() => {
              setFile(null)
              setColumns([])
              setPreview([])
            }}
            className="btn-secondary"
          >
            Reset
          </button>
          <button
            type="submit"
            disabled={!file || isUploading || columns.length === 0}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isUploading ? 'Uploading...' : 'Upload & Process'}
          </button>
        </div>
      </form>
    </div>
  )
}

