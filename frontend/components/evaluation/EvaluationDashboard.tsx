'use client'

import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

interface EvaluationDashboardProps {
  projectId: string
}

interface EvaluationMetric {
  metric_id: string
  metric_name: string
  metric_type: string
  value: number
  comparison_group: string
  details: any
  timestamp: string
}

export function EvaluationDashboard({ projectId }: EvaluationDashboardProps) {
  const { data: evaluation, isLoading } = useQuery(
    ['evaluation', projectId],
    async () => {
      const response = await api.get(`/evaluation/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  if (isLoading) {
    return <div className="text-center py-8">Loading evaluation metrics...</div>
  }

  if (!evaluation || !evaluation.metrics || evaluation.metrics.length === 0) {
    return (
      <div className="card text-center py-8">
        <p className="text-gray-600 mb-4">No evaluation metrics computed yet.</p>
        <button
          onClick={async () => {
            try {
              await api.post(`/evaluation/${projectId}/compute`, {
                metric_types: ['irr', 'accuracy', 'confidence'],
              })
              alert('Evaluation computation started. Check back in a few moments.')
            } catch (error: any) {
              alert(error.response?.data?.detail || 'Failed to start evaluation')
            }
          }}
          className="btn-primary"
        >
          Compute Metrics
        </button>
      </div>
    )
  }

  const irrMetrics = evaluation.metrics.filter((m: EvaluationMetric) => m.metric_type === 'irr')
  const accuracyMetrics = evaluation.metrics.filter((m: EvaluationMetric) => m.metric_type === 'accuracy')

  const chartData = irrMetrics.map((m: EvaluationMetric) => ({
    name: m.comparison_group?.replace(/_/g, ' ') || m.metric_name,
    value: parseFloat(m.value?.toString() || '0'),
  }))

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Evaluation Metrics</h2>
        <button
          onClick={async () => {
            try {
              await api.post(`/evaluation/${projectId}/compute`, {
                metric_types: ['irr', 'accuracy', 'confidence'],
              })
              alert('Evaluation computation started. Check back in a few moments.')
            } catch (error: any) {
              alert(error.response?.data?.detail || 'Failed to start evaluation')
            }
          }}
          className="btn-primary text-sm"
        >
          Recompute Metrics
        </button>
      </div>

      {evaluation.summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="card">
            <div className="text-sm text-gray-500">Total Coders</div>
            <div className="text-2xl font-bold">{evaluation.summary.total_coders}</div>
          </div>
          <div className="card">
            <div className="text-sm text-gray-500">Total Agents</div>
            <div className="text-2xl font-bold">{evaluation.summary.total_agents}</div>
          </div>
          <div className="card">
            <div className="text-sm text-gray-500">Total Items</div>
            <div className="text-2xl font-bold">{evaluation.summary.total_items}</div>
          </div>
          <div className="card">
            <div className="text-sm text-gray-500">Last Computed</div>
            <div className="text-sm font-medium">
              {new Date(evaluation.summary.computed_at).toLocaleDateString()}
            </div>
          </div>
        </div>
      )}

      {chartData.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Inter-Rater Reliability (IRR)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#3b82f6" name="Cohen's κ" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">All Metrics</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Metric Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Value
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Comparison Group
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Date
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {evaluation.metrics.map((metric: EvaluationMetric) => (
                <tr key={metric.metric_id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {metric.metric_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      metric.metric_type === 'irr' ? 'bg-blue-100 text-blue-800' :
                      metric.metric_type === 'accuracy' ? 'bg-green-100 text-green-800' :
                      'bg-purple-100 text-purple-800'
                    }`}>
                      {metric.metric_type}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    {metric.value ? parseFloat(metric.value.toString()).toFixed(4) : '-'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {metric.comparison_group || '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(metric.timestamp).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

