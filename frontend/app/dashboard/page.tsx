'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/store/auth'
import { AppLayout } from '@/components/layout/AppLayout'
import { useQuery } from 'react-query'
import { api } from '@/lib/api'
import Link from 'next/link'

interface Project {
  project_id: string
  name: string
  description?: string
  status: string
  item_count: number
  coder_count: number
  created_at: string
}

export default function DashboardPage() {
  const router = useRouter()
  const { isAuthenticated } = useAuthStore()

  const { data: projects, isLoading } = useQuery<{ projects: Project[]; total: number }>(
    'projects',
    async () => {
      const response = await api.get('/projects')
      return response.data
    },
    {
      enabled: isAuthenticated,
    }
  )

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, router])

  if (!isAuthenticated) {
    return null
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold">Projects</h1>
          <Link href="/projects/new" className="btn-primary">
            + New Project
          </Link>
        </div>

        {isLoading ? (
          <div className="text-center py-8">Loading projects...</div>
        ) : projects?.projects.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            No projects yet. Create your first project to get started.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {projects?.projects.map((project) => (
              <Link
                key={project.project_id}
                href={`/projects/${project.project_id}`}
                className="card hover:shadow-lg transition-shadow"
              >
                <h3 className="text-xl font-semibold mb-2">{project.name}</h3>
                {project.description && (
                  <p className="text-gray-600 text-sm mb-4">{project.description}</p>
                )}
                <div className="flex justify-between text-sm text-gray-500">
                  <span>Status: {project.status}</span>
                  <span>{project.item_count} items</span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </AppLayout>
  )
}

