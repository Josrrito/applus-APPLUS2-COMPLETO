import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { projectsApi, modulesApi } from '../services/api'

interface Project {
  id: number
  name: string
  description: string
  status: string
  current_phase: string
  function_space: any
  screen_map: any
  architecture: any
  design_system: any
  export_config: any
}

interface PhaseResult {
  status: string
  phases: { phase: string; status: string }[]
  errors: string[]
  [key: string]: any
}

export default function ProjectView() {
  const { id } = useParams()
  const [project, setProject] = useState<Project | null>(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState<string | null>(null)
  const [result, setResult] = useState<PhaseResult | null>(null)
  const [description, setDescription] = useState('')

  useEffect(() => {
    loadProject()
  }, [id])

  const loadProject = async () => {
    try {
      const res = await projectsApi.get(Number(id))
      setProject(res.data)
      setDescription(res.data.description || '')
    } catch (err) {
      console.error('Failed to load project', err)
    } finally {
      setLoading(false)
    }
  }

  const runM0 = async () => {
    if (!project) return
    setRunning('m0')
    setResult(null)
    try {
      const res = await modulesApi.runDiscovery(project.id, description)
      setResult(res.data)
      loadProject()
    } catch (err: any) {
      setResult({ status: 'error', phases: [], errors: [err.message || 'M0 failed'] })
    } finally {
      setRunning(null)
    }
  }

  const runM1 = async () => {
    if (!project) return
    setRunning('m1')
    setResult(null)
    try {
      const res = await modulesApi.runCodegen(project.id)
      setResult(res.data)
      loadProject()
    } catch (err: any) {
      setResult({ status: 'error', phases: [], errors: [err.response?.data?.detail || 'M1 failed'] })
    } finally {
      setRunning(null)
    }
  }

  const runM2UX = async () => {
    if (!project) return
    setRunning('m2-ux')
    setResult(null)
    try {
      const res = await modulesApi.runUX(project.id)
      setResult(res.data)
      loadProject()
    } catch (err: any) {
      setResult({ status: 'error', phases: [], errors: [err.response?.data?.detail || 'M2 UX failed'] })
    } finally {
      setRunning(null)
    }
  }

  const runM2Export = async () => {
    if (!project) return
    setRunning('m2-export')
    setResult(null)
    try {
      const res = await modulesApi.runExport(project.id, ['web'])
      setResult(res.data)
      loadProject()
    } catch (err: any) {
      setResult({ status: 'error', phases: [], errors: [err.response?.data?.detail || 'M2 Export failed'] })
    } finally {
      setRunning(null)
    }
  }

  if (loading) {
    return <div className="text-center py-8">Loading project...</div>
  }

  if (!project) {
    return <div className="text-center py-8 text-red-400">Project not found</div>
  }

  const phases = [
    { id: 'm0', name: 'M0 Discovery', status: project.function_space ? 'done' : 'pending' },
    { id: 'm1', name: 'M1 Code Gen', status: project.architecture ? 'done' : 'pending' },
    { id: 'm2-ux', name: 'M2 UX Design', status: project.design_system ? 'done' : 'pending' },
    { id: 'm2-export', name: 'M2 Export', status: project.export_config ? 'done' : 'pending' },
  ]

  return (
    <div>
      <div className="flex items-center gap-4 mb-6">
        <Link to="/" className="text-gray-400 hover:text-white">← Back</Link>
        <h1 className="text-2xl font-bold">{project.name}</h1>
        <span className="px-2 py-1 text-xs bg-gray-700 rounded">{project.status}</span>
      </div>

      {/* Pipeline Progress */}
      <div className="bg-gray-800 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Pipeline Progress</h2>
        <div className="flex gap-2">
          {phases.map((phase, i) => (
            <div key={phase.id} className="flex-1">
              <div className={`h-2 rounded ${phase.status === 'done' ? 'bg-green-500' : 'bg-gray-600'}`} />
              <p className="text-xs text-center mt-1 text-gray-400">{phase.name}</p>
            </div>
          ))}
        </div>
      </div>

      {/* App Description */}
      <div className="bg-gray-800 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">App Description</h2>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="w-full h-32 px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white"
          placeholder="Describe your application in detail..."
        />
      </div>

      {/* Action Buttons */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <button
          onClick={runM0}
          disabled={running !== null}
          className="px-4 py-3 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white rounded-md"
        >
          {running === 'm0' ? 'Running...' : 'Run M0 Discovery'}
        </button>
        <button
          onClick={runM1}
          disabled={running !== null || !project.function_space}
          className="px-4 py-3 bg-yellow-600 hover:bg-yellow-700 disabled:opacity-50 text-white rounded-md"
        >
          {running === 'm1' ? 'Running...' : 'Run M1 CodeGen'}
        </button>
        <button
          onClick={runM2UX}
          disabled={running !== null || !project.screen_map}
          className="px-4 py-3 bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white rounded-md"
        >
          {running === 'm2-ux' ? 'Running...' : 'Run M2 UX'}
        </button>
        <button
          onClick={runM2Export}
          disabled={running !== null || !project.design_system}
          className="px-4 py-3 bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white rounded-md"
        >
          {running === 'm2-export' ? 'Running...' : 'Export App'}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="bg-gray-800 rounded-lg p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">
            Result: {result.status === 'ok' ? '✓ Success' : '✗ Error'}
          </h2>
          {result.errors?.length > 0 && (
            <div className="bg-red-900/30 text-red-300 p-3 rounded mb-4">
              {result.errors.map((e, i) => <p key={i}>{e}</p>)}
            </div>
          )}
          {result.phases?.length > 0 && (
            <div className="space-y-1">
              {result.phases.map((p, i) => (
                <div key={i} className="flex items-center gap-2 text-sm">
                  <span className={p.status === 'ok' ? 'text-green-400' : 'text-red-400'}>
                    {p.status === 'ok' ? '✓' : '✗'}
                  </span>
                  <span>{p.phase}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Data Preview */}
      <div className="grid md:grid-cols-2 gap-6">
        {project.function_space && (
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="font-semibold mb-2">Function Space (M0)</h3>
            <pre className="text-xs text-gray-400 overflow-auto max-h-48">
              {JSON.stringify(project.function_space, null, 2).slice(0, 1000)}
            </pre>
          </div>
        )}
        {project.architecture && (
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="font-semibold mb-2">Architecture (M1)</h3>
            <pre className="text-xs text-gray-400 overflow-auto max-h-48">
              {JSON.stringify(project.architecture, null, 2).slice(0, 1000)}
            </pre>
          </div>
        )}
        {project.design_system && (
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="font-semibold mb-2">Design System (M2)</h3>
            <pre className="text-xs text-gray-400 overflow-auto max-h-48">
              {JSON.stringify(project.design_system, null, 2).slice(0, 1000)}
            </pre>
          </div>
        )}
        {project.export_config && (
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="font-semibold mb-2">Export Config (M2)</h3>
            <pre className="text-xs text-gray-400 overflow-auto max-h-48">
              {JSON.stringify(project.export_config, null, 2).slice(0, 1000)}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}
