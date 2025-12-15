'use client'

import { useState, useRef, useEffect } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface DataItem {
  item_id: string
  content_text: string
  modality: string
}

interface CodeDefinition {
  code_id: string
  name: string
  modality: string
  description?: string
}

interface SelectedSpan {
  start: number
  end: number
  codeId: string
  codeName: string
}

interface TextCodingViewProps {
  itemId: string
  projectId: string
}

export function TextCodingView({ itemId, projectId }: TextCodingViewProps) {
  const queryClient = useQueryClient()
  const textRef = useRef<HTMLDivElement>(null)
  const [selectedText, setSelectedText] = useState<{ start: number; end: number } | null>(null)
  const [selectedCode, setSelectedCode] = useState<string>('')
  const [spans, setSpans] = useState<SelectedSpan[]>([])
  const [confidence, setConfidence] = useState(0.8)

  const { data: item } = useQuery<DataItem>(
    ['dataItem', itemId],
    async () => {
      const response = await api.get(`/data/projects/${projectId}/data?item_ids=${itemId}`)
      return response.data.items[0]
    },
    { enabled: !!itemId }
  )

  const { data: scheme } = useQuery<{ code_definitions: CodeDefinition[] }>(
    ['scheme', projectId],
    async () => {
      const response = await api.get(`/schemes/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  useEffect(() => {
    const handleSelection = () => {
      const selection = window.getSelection()
      if (selection && selection.rangeCount > 0) {
        const range = selection.getRangeAt(0)
        if (textRef.current && textRef.current.contains(range.commonAncestorContainer)) {
          const text = textRef.current.innerText
          const start = text.indexOf(range.toString())
          const end = start + range.toString().length
          if (start >= 0 && end > start) {
            setSelectedText({ start, end })
          }
        }
      }
    }

    document.addEventListener('mouseup', handleSelection)
    return () => document.removeEventListener('mouseup', handleSelection)
  }, [])

  const handleAddSpan = () => {
    if (!selectedText || !selectedCode) {
      toast.error('Please select text and a code')
      return
    }

    const code = scheme?.code_definitions.find(c => c.code_id === selectedCode)
    if (!code) return

    setSpans([...spans, {
      ...selectedText,
      codeId: selectedCode,
      codeName: code.name,
    }])
    setSelectedText(null)
    setSelectedCode('')
    window.getSelection()?.removeAllRanges()
  }

  const handleRemoveSpan = (index: number) => {
    setSpans(spans.filter((_, i) => i !== index))
  }

  const handleSubmit = async () => {
    if (spans.length === 0) {
      toast.error('Please add at least one code annotation')
      return
    }

    try {
      // Group spans by code
      const codesMap = new Map<string, number[]>()
      spans.forEach(span => {
        if (!codesMap.has(span.codeId)) {
          codesMap.set(span.codeId, [])
        }
        codesMap.get(span.codeId)!.push(span.start, span.end)
      })

      const assignedCodes = Array.from(codesMap.entries()).map(([codeId, spansArray]) => ({
        code_id: codeId,
        confidence,
        spans_json: [spansArray],
        regions_json: [],
      }))

      await api.post(`/code/${itemId}`, {
        assigned_codes: assignedCodes,
        source_type: 'human',
      })

      toast.success('Coding submitted successfully!')
      queryClient.invalidateQueries(['coding', itemId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to submit coding')
    }
  }

  if (!item || !item.content_text) {
    return <div className="text-center py-8">No text content available</div>
  }

  // Render text with highlights
  const renderTextWithSpans = () => {
    let text = item.content_text
    const sortedSpans = [...spans].sort((a, b) => a.start - b.start)
    
    // Build highlighted text
    const parts: JSX.Element[] = []
    let lastIndex = 0

    sortedSpans.forEach((span, idx) => {
      // Add text before span
      if (span.start > lastIndex) {
        parts.push(
          <span key={`text-${idx}`}>
            {text.substring(lastIndex, span.start)}
          </span>
        )
      }
      
      // Add highlighted span
      parts.push(
        <span
          key={`span-${idx}`}
          className="annotation-span bg-purple-100 border-purple-400 border-dashed border-2"
          title={span.codeName}
        >
          {text.substring(span.start, span.end)}
        </span>
      )
      
      lastIndex = span.end
    })

    // Add remaining text
    if (lastIndex < text.length) {
      parts.push(
        <span key="text-end">
          {text.substring(lastIndex)}
        </span>
      )
    }

    return parts
  }

  return (
    <div className="grid grid-cols-3 gap-6 h-full">
      <div className="col-span-2">
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Text Content</h3>
          <div
            ref={textRef}
            className="p-4 border border-gray-300 rounded-md min-h-[400px] whitespace-pre-wrap"
            style={{ userSelect: 'text' }}
          >
            {renderTextWithSpans()}
          </div>
          {selectedText && (
            <div className="mt-4 p-3 bg-blue-50 rounded-md">
              <p className="text-sm text-gray-700">
                Selected: "{item.content_text.substring(selectedText.start, selectedText.end)}"
              </p>
              <button
                onClick={handleAddSpan}
                className="mt-2 btn-primary text-sm"
                disabled={!selectedCode}
              >
                Add Annotation
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="col-span-1">
        <div className="card space-y-4">
          <div>
            <h3 className="text-lg font-semibold mb-4">Coding Scheme</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {scheme?.code_definitions
                .filter(c => c.modality === 'text' || c.modality === 'both')
                .map(code => (
                  <label
                    key={code.code_id}
                    className={`block p-2 rounded cursor-pointer ${
                      selectedCode === code.code_id
                        ? 'bg-blue-100 border-2 border-blue-500'
                        : 'bg-gray-50 hover:bg-gray-100'
                    }`}
                  >
                    <input
                      type="radio"
                      name="code"
                      value={code.code_id}
                      checked={selectedCode === code.code_id}
                      onChange={(e) => setSelectedCode(e.target.value)}
                      className="sr-only"
                    />
                    <div className="font-medium">{code.name}</div>
                    {code.description && (
                      <div className="text-xs text-gray-600 mt-1">{code.description}</div>
                    )}
                  </label>
                ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Confidence: {confidence.toFixed(2)}
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.01"
              value={confidence}
              onChange={(e) => setConfidence(parseFloat(e.target.value))}
              className="w-full"
            />
          </div>

          <div>
            <h4 className="text-sm font-medium mb-2">Annotations ({spans.length})</h4>
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {spans.map((span, idx) => (
                <div key={idx} className="p-2 bg-gray-50 rounded text-sm">
                  <div className="flex justify-between items-start">
                    <div>
                      <span className="font-medium">{span.codeName}</span>
                      <p className="text-xs text-gray-600 mt-1">
                        {item.content_text.substring(span.start, Math.min(span.start + 30, span.end))}...
                      </p>
                    </div>
                    <button
                      onClick={() => handleRemoveSpan(idx)}
                      className="text-red-600 hover:text-red-800 text-xs"
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            onClick={handleSubmit}
            disabled={spans.length === 0}
            className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Submit Coding
          </button>
        </div>
      </div>
    </div>
  )
}

