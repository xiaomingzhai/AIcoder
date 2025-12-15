'use client'

import { useState, useRef, useEffect } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface DataItem {
  item_id: string
  storage_url: string
  modality: string
}

interface CodeDefinition {
  code_id: string
  name: string
  modality: string
  description?: string
}

interface Region {
  id: string
  codeId: string
  codeName: string
  type: 'rectangle' | 'polygon'
  coordinates: number[][]
}

interface ImageCodingViewProps {
  itemId: string
  projectId: string
}

type DrawingMode = 'rectangle' | 'polygon' | 'select' | null

export function ImageCodingView({ itemId, projectId }: ImageCodingViewProps) {
  const queryClient = useQueryClient()
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const imageRef = useRef<HTMLImageElement>(null)
  const [imageLoaded, setImageLoaded] = useState(false)
  const [drawingMode, setDrawingMode] = useState<DrawingMode>(null)
  const [selectedCode, setSelectedCode] = useState<string>('')
  const [regions, setRegions] = useState<Region[]>([])
  const [selectedRegion, setSelectedRegion] = useState<string | null>(null)
  const [confidence, setConfidence] = useState(0.8)
  const [isDrawing, setIsDrawing] = useState(false)
  const [startPoint, setStartPoint] = useState<{ x: number; y: number } | null>(null)
  const [currentPath, setCurrentPath] = useState<number[][]>([])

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
    if (imageLoaded && canvasRef.current && imageRef.current) {
      drawCanvas()
    }
  }, [imageLoaded, regions, selectedRegion])

  const drawCanvas = () => {
    const canvas = canvasRef.current
    const image = imageRef.current
    if (!canvas || !image) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Draw image
    ctx.drawImage(image, 0, 0, canvas.width, canvas.height)

    // Draw regions
    regions.forEach((region) => {
      ctx.strokeStyle = selectedRegion === region.id ? '#ef4444' : '#8b5cf6'
      ctx.lineWidth = 2
      ctx.setLineDash([5, 5])

      if (region.type === 'rectangle' && region.coordinates.length >= 2) {
        const [x1, y1] = region.coordinates[0]
        const [x2, y2] = region.coordinates[1]
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1)
      } else if (region.type === 'polygon' && region.coordinates.length >= 3) {
        ctx.beginPath()
        ctx.moveTo(region.coordinates[0][0], region.coordinates[0][1])
        region.coordinates.slice(1).forEach(([x, y]) => {
          ctx.lineTo(x, y)
        })
        ctx.closePath()
        ctx.stroke()
      }

      // Draw label
      if (region.coordinates.length > 0) {
        ctx.fillStyle = 'rgba(139, 92, 246, 0.8)'
        ctx.fillRect(region.coordinates[0][0], region.coordinates[0][1] - 20, 100, 20)
        ctx.fillStyle = 'white'
        ctx.font = '12px sans-serif'
        ctx.fillText(region.codeName, region.coordinates[0][0] + 5, region.coordinates[0][1] - 5)
      }
    })

    // Draw current path if drawing
    if (isDrawing && currentPath.length > 0) {
      ctx.strokeStyle = '#3b82f6'
      ctx.lineWidth = 2
      ctx.setLineDash([])
      ctx.beginPath()
      ctx.moveTo(currentPath[0][0], currentPath[0][1])
      currentPath.slice(1).forEach(([x, y]) => {
        ctx.lineTo(x, y)
      })
      ctx.stroke()
    }
  }

  const handleImageLoad = () => {
    if (canvasRef.current && imageRef.current) {
      canvasRef.current.width = imageRef.current.width
      canvasRef.current.height = imageRef.current.height
      setImageLoaded(true)
    }
  }

  const getCanvasCoordinates = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current
    if (!canvas) return { x: 0, y: 0 }

    const rect = canvas.getBoundingClientRect()
    const scaleX = canvas.width / rect.width
    const scaleY = canvas.height / rect.height

    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    }
  }

  const handleCanvasMouseDown = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!drawingMode || !selectedCode) {
      toast.error('Please select a drawing tool and a code first')
      return
    }

    const code = scheme?.code_definitions.find(c => c.code_id === selectedCode)
    if (!code) return

    const coords = getCanvasCoordinates(e)

    if (drawingMode === 'rectangle') {
      setIsDrawing(true)
      setStartPoint(coords)
      setCurrentPath([[coords.x, coords.y]])
    } else if (drawingMode === 'polygon') {
      setIsDrawing(true)
      setCurrentPath([[coords.x, coords.y]])
    } else if (drawingMode === 'select') {
      // Check if clicking on a region
      const clickedRegion = regions.find(region => {
        if (region.type === 'rectangle' && region.coordinates.length >= 2) {
          const [x1, y1] = region.coordinates[0]
          const [x2, y2] = region.coordinates[1]
          return coords.x >= Math.min(x1, x2) && coords.x <= Math.max(x1, x2) &&
                 coords.y >= Math.min(y1, y2) && coords.y <= Math.max(y1, y2)
        }
        return false
      })
      setSelectedRegion(clickedRegion?.id || null)
    }
  }

  const handleCanvasMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!isDrawing) return

    const coords = getCanvasCoordinates(e)

    if (drawingMode === 'rectangle' && startPoint) {
      setCurrentPath([
        [startPoint.x, startPoint.y],
        [coords.x, coords.y],
      ])
    } else if (drawingMode === 'polygon') {
      setCurrentPath([...currentPath, [coords.x, coords.y]])
    }
  }

  const handleCanvasMouseUp = () => {
    if (!isDrawing || !drawingMode || !selectedCode) return

    const code = scheme?.code_definitions.find(c => c.code_id === selectedCode)
    if (!code) return

    if (drawingMode === 'rectangle' && currentPath.length >= 2) {
      const newRegion: Region = {
        id: `region-${Date.now()}`,
        codeId: selectedCode,
        codeName: code.name,
        type: 'rectangle',
        coordinates: currentPath,
      }
      setRegions([...regions, newRegion])
    } else if (drawingMode === 'polygon' && currentPath.length >= 3) {
      const newRegion: Region = {
        id: `region-${Date.now()}`,
        codeId: selectedCode,
        codeName: code.name,
        type: 'polygon',
        coordinates: currentPath,
      }
      setRegions([...regions, newRegion])
    }

    setIsDrawing(false)
    setStartPoint(null)
    setCurrentPath([])
    setDrawingMode(null)
  }

  const handleRemoveRegion = (regionId: string) => {
    setRegions(regions.filter(r => r.id !== regionId))
    if (selectedRegion === regionId) {
      setSelectedRegion(null)
    }
  }

  const handleSubmit = async () => {
    if (regions.length === 0) {
      toast.error('Please add at least one region annotation')
      return
    }

    try {
      const assignedCodes = regions.map(region => ({
        code_id: region.codeId,
        confidence,
        spans_json: [],
        regions_json: [{
          type: region.type,
          coordinates: region.coordinates,
        }],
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

  if (!item || !item.storage_url) {
    return <div className="text-center py-8">No image available</div>
  }

  return (
    <div className="grid grid-cols-3 gap-6 h-full">
      <div className="col-span-2">
        <div className="card">
          <div className="mb-4 flex gap-2">
            <button
              onClick={() => setDrawingMode('select')}
              className={`px-3 py-1 rounded text-sm ${
                drawingMode === 'select' ? 'bg-blue-600 text-white' : 'bg-gray-200'
              }`}
            >
              Select
            </button>
            <button
              onClick={() => setDrawingMode('rectangle')}
              className={`px-3 py-1 rounded text-sm ${
                drawingMode === 'rectangle' ? 'bg-blue-600 text-white' : 'bg-gray-200'
              }`}
            >
              Rectangle
            </button>
            <button
              onClick={() => setDrawingMode('polygon')}
              className={`px-3 py-1 rounded text-sm ${
                drawingMode === 'polygon' ? 'bg-blue-600 text-white' : 'bg-gray-200'
              }`}
            >
              Polygon
            </button>
          </div>
          <div className="relative border border-gray-300 rounded-md overflow-auto">
            <img
              ref={imageRef}
              src={item.storage_url}
              alt="Coding target"
              onLoad={handleImageLoad}
              className="max-w-full h-auto"
              style={{ display: 'none' }}
            />
            <canvas
              ref={canvasRef}
              onMouseDown={handleCanvasMouseDown}
              onMouseMove={handleCanvasMouseMove}
              onMouseUp={handleCanvasMouseUp}
              className="cursor-crosshair"
            />
          </div>
        </div>
      </div>

      <div className="col-span-1">
        <div className="card space-y-4">
          <div>
            <h3 className="text-lg font-semibold mb-4">Coding Scheme</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {scheme?.code_definitions
                .filter(c => c.modality === 'image' || c.modality === 'both')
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
            <h4 className="text-sm font-medium mb-2">Regions ({regions.length})</h4>
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {regions.map((region) => (
                <div
                  key={region.id}
                  className={`p-2 rounded text-sm ${
                    selectedRegion === region.id ? 'bg-blue-50 border-2 border-blue-500' : 'bg-gray-50'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <span className="font-medium">{region.codeName}</span>
                      <p className="text-xs text-gray-600 mt-1">{region.type}</p>
                    </div>
                    <button
                      onClick={() => handleRemoveRegion(region.id)}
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
            disabled={regions.length === 0}
            className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Submit Coding
          </button>
        </div>
      </div>
    </div>
  )
}

