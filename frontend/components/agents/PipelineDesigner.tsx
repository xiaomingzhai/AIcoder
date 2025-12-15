'use client'

import { useState, useRef } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface AIAgent {
  agent_id: string
  name: string
  role: string
  modality: string
}

interface PipelineDesignerProps {
  projectId: string
}

interface AgentNode {
  agentId: string
  x: number
  y: number
}

export function PipelineDesigner({ projectId }: PipelineDesignerProps) {
  const queryClient = useQueryClient()
  const canvasRef = useRef<HTMLDivElement>(null)
  const [nodes, setNodes] = useState<AgentNode[]>([])
  const [connections, setConnections] = useState<Array<{ from: string; to: string }>>([])
  const [draggedNode, setDraggedNode] = useState<string | null>(null)
  const [selectedNode, setSelectedNode] = useState<string | null>(null)

  const { data: agents } = useQuery<AIAgent[]>(
    ['agents', projectId],
    async () => {
      const response = await api.get(`/agents/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  const { data: project } = useQuery(
    ['project', projectId],
    async () => {
      const response = await api.get(`/projects/${projectId}`)
      return response.data
    },
    { enabled: !!projectId }
  )

  const handleAddAgent = (agentId: string) => {
    if (nodes.find(n => n.agentId === agentId)) {
      toast.error('Agent already added to pipeline')
      return
    }

    const newNode: AgentNode = {
      agentId,
      x: 100 + nodes.length * 200,
      y: 150,
    }
    setNodes([...nodes, newNode])
  }

  const handleRemoveNode = (agentId: string) => {
    setNodes(nodes.filter(n => n.agentId !== agentId))
    setConnections(connections.filter(c => c.from !== agentId && c.to !== agentId))
  }

  const handleConnect = (fromId: string, toId: string) => {
    if (connections.find(c => c.from === fromId && c.to === toId)) {
      toast.error('Connection already exists')
      return
    }
    setConnections([...connections, { from: fromId, to: toId }])
  }

  const handleSave = async () => {
    if (nodes.length === 0) {
      toast.error('Please add at least one agent to the pipeline')
      return
    }

    try {
      const pipeline = {
        type: 'dag',
        agents: nodes.map((node, idx) => ({
          agent_id: node.agentId,
          order: idx + 1,
          dependencies: connections
            .filter(c => c.to === node.agentId)
            .map(c => c.from),
        })),
        parallel_groups: [],
      }

      await api.post(`/agents/${projectId}/pipeline`, { pipeline })
      toast.success('Pipeline saved successfully!')
      queryClient.invalidateQueries(['project', projectId])
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to save pipeline')
    }
  }

  const getAgentById = (agentId: string) => {
    return agents?.find(a => a.agent_id === agentId)
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Pipeline Designer</h2>
        <button onClick={handleSave} className="btn-primary">
          Save Pipeline
        </button>
      </div>

      <div className="grid grid-cols-4 gap-6">
        <div className="col-span-1">
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Available Agents</h3>
            <div className="space-y-2">
              {agents?.map(agent => (
                <div
                  key={agent.agent_id}
                  className="p-3 bg-gray-50 rounded cursor-move hover:bg-gray-100"
                  draggable
                  onDragStart={(e) => {
                    e.dataTransfer.setData('agentId', agent.agent_id)
                  }}
                >
                  <div className="font-medium text-sm">{agent.name}</div>
                  <div className="text-xs text-gray-600">{agent.role}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="col-span-3">
          <div
            ref={canvasRef}
            className="card relative min-h-[500px] bg-gray-50 overflow-auto"
            onDrop={(e) => {
              e.preventDefault()
              const agentId = e.dataTransfer.getData('agentId')
              if (agentId) {
                handleAddAgent(agentId)
              }
            }}
            onDragOver={(e) => {
              e.preventDefault()
            }}
          >
            {nodes.length === 0 ? (
              <div className="absolute inset-0 flex items-center justify-center text-gray-400">
                Drag agents from the left panel to build your pipeline
              </div>
            ) : (
              <>
                {/* Draw connections */}
                <svg className="absolute inset-0 pointer-events-none" style={{ zIndex: 1 }}>
                  {connections.map((conn, idx) => {
                    const fromNode = nodes.find(n => n.agentId === conn.from)
                    const toNode = nodes.find(n => n.agentId === conn.to)
                    if (!fromNode || !toNode) return null

                    return (
                      <line
                        key={idx}
                        x1={fromNode.x + 100}
                        y1={fromNode.y + 50}
                        x2={toNode.x + 100}
                        y2={toNode.y + 50}
                        stroke="#8b5cf6"
                        strokeWidth="2"
                        markerEnd="url(#arrowhead)"
                      />
                    )
                  })}
                  <defs>
                    <marker
                      id="arrowhead"
                      markerWidth="10"
                      markerHeight="10"
                      refX="9"
                      refY="3"
                      orient="auto"
                    >
                      <polygon points="0 0, 10 3, 0 6" fill="#8b5cf6" />
                    </marker>
                  </defs>
                </svg>

                {/* Draw nodes */}
                {nodes.map((node) => {
                  const agent = getAgentById(node.agentId)
                  if (!agent) return null

                  return (
                    <div
                      key={node.agentId}
                      className={`absolute bg-white border-2 rounded-lg p-4 cursor-move ${
                        selectedNode === node.agentId ? 'border-blue-500' : 'border-gray-300'
                      }`}
                      style={{
                        left: node.x,
                        top: node.y,
                        width: 200,
                        zIndex: 2,
                      }}
                      draggable
                      onDragStart={() => setDraggedNode(node.agentId)}
                      onDragEnd={(e) => {
                        if (canvasRef.current) {
                          const rect = canvasRef.current.getBoundingClientRect()
                          const newX = e.clientX - rect.left - 100
                          const newY = e.clientY - rect.top - 25
                          setNodes(nodes.map(n =>
                            n.agentId === node.agentId
                              ? { ...n, x: Math.max(0, newX), y: Math.max(0, newY) }
                              : n
                          ))
                        }
                        setDraggedNode(null)
                      }}
                      onClick={() => setSelectedNode(node.agentId)}
                    >
                      <div className="flex justify-between items-start mb-2">
                        <div>
                          <div className="font-semibold">{agent.name}</div>
                          <div className="text-xs text-gray-600">{agent.role}</div>
                        </div>
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            handleRemoveNode(node.agentId)
                          }}
                          className="text-red-600 hover:text-red-800 text-xs"
                        >
                          ×
                        </button>
                      </div>
                      <div className="mt-2 flex gap-1">
                        {nodes
                          .filter(n => n.agentId !== node.agentId)
                          .map(targetNode => (
                            <button
                              key={targetNode.agentId}
                              onClick={(e) => {
                                e.stopPropagation()
                                handleConnect(node.agentId, targetNode.agentId)
                              }}
                              className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                            >
                              → {getAgentById(targetNode.agentId)?.name.substring(0, 10)}
                            </button>
                          ))}
                      </div>
                    </div>
                  )
                })}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

