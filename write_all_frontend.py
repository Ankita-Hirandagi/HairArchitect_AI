import os

components_dir = 'c:/Users/hp/Desktop/hairr/frontend/src/components'
services_dir = 'c:/Users/hp/Desktop/hairr/frontend/src/services'
public_dir = 'c:/Users/hp/Desktop/hairr/frontend/public'

os.makedirs(components_dir, exist_ok=True)
os.makedirs(services_dir, exist_ok=True)
os.makedirs(public_dir, exist_ok=True)

# ImageUploader.tsx
image_uploader = '''import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, Camera, FileImage, Loader2, X } from 'lucide-react'

interface ImageUploaderProps {
  onUpload: (file: File, preview: string) => void
  isLoading: boolean
}

export default function ImageUploader({ onUpload, isLoading }: ImageUploaderProps) {
  const [preview, setPreview] = useState<string | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0]
      const reader = new FileReader()
      reader.onload = (e) => {
        const result = e.target?.result as string
        setPreview(result)
        onUpload(file, result)
      }
      reader.readAsDataURL(file)
    }
  }, [onUpload])

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
    disabled: isLoading,
  })

  const handleCameraCapture = () => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = 'image/*'
    input.capture = 'user'
    input.onchange = (e: Event) => {
      const file = (e.target as HTMLInputElement).files?.[0]
      if (file) {
        const reader = new FileReader()
        reader.onload = (ev) => {
          const result = ev.target?.result as string
          setPreview(result)
          onUpload(file, result)
        }
        reader.readAsDataURL(file)
      }
    }
    input.click()
  }

  const clearPreview = () => {
    setPreview(null)
  }

  return (
    <div className="max-w-2xl mx-auto">
      <AnimatePresence mode="wait">
        {!preview ? (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
          >
            <div
              {...getRootProps()}
              className={`relative border-2 border-dashed rounded-3xl p-12 text-center cursor-pointer transition-all duration-300 ${
                isDragActive
                  ? 'border-medical-500 bg-medical-50 dark:bg-medical-900/20 scale-[1.02]'
                  : isDragReject
                    ? 'border-red-500 bg-red-50 dark:bg-red-900/20'
                    : 'border-slate-300 dark:border-slate-700 hover:border-medical-400 dark:hover:border-medical-600 hover:bg-slate-50 dark:hover:bg-slate-900/50'
              }`}
            >
              <input {...getInputProps()} />
              <motion.div
                animate={isDragActive ? { y: [0, -10, 0] } : {}}
                transition={{ repeat: Infinity, duration: 1.5 }}
              >
                <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-medical-100 to-medical-200 dark:from-medical-900/30 dark:to-medical-800/30 flex items-center justify-center">
                  <Upload className="w-10 h-10 text-medical-600 dark:text-medical-400" />
                </div>
              </motion.div>
              <h3 className="text-xl font-semibold mb-2">
                {isDragActive ? 'Drop your image here' : 'Upload your photo'}
              </h3>
              <p className="text-slate-500 dark:text-slate-400 mb-6">
                Drag & drop or click to browse. Supports JPG, PNG (max 10MB)
              </p>
              <div className="flex items-center justify-center gap-4">
                <motion.button
                  type="button"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={(e) => {
                    e.stopPropagation()
                    handleCameraCapture()
                  }}
                  className="flex items-center gap-2 px-6 py-3 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors text-sm font-medium"
                >
                  <Camera className="w-4 h-4" />
                  Camera
                </motion.button>
              </div>
              <div className="mt-8 flex items-center justify-center gap-6 text-xs text-slate-400">
                <span className="flex items-center gap-1">
                  <FileImage className="w-3 h-3" />
                  Clear face photo
                </span>
                <span className="flex items-center gap-1">
                  <FileImage className="w-3 h-3" />
                  Good lighting
                </span>
                <span className="flex items-center gap-1">
                  <FileImage className="w-3 h-3" />
                  Front-facing
                </span>
              </div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="preview"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="relative"
          >
            <div className="relative rounded-2xl overflow-hidden shadow-2xl">
              <img
                src={preview}
                alt="Uploaded preview"
                className="w-full h-auto max-h-[500px] object-contain"
              />
              {isLoading && (
                <div className="absolute inset-0 bg-black/50 backdrop-blur-sm flex flex-col items-center justify-center">
                  <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
                  >
                    <Loader2 className="w-12 h-12 text-white" />
                  </motion.div>
                  <motion.p
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.3 }}
                    className="mt-4 text-white font-medium"
                  >
                    Analyzing facial features...
                  </motion.p>
                  <div className="mt-4 w-48 h-1 bg-white/20 rounded-full overflow-hidden">
                    <motion.div
                      className="h-full bg-medical-400"
                      initial={{ width: '0%' }}
                      animate={{ width: '100%' }}
                      transition={{ duration: 3, ease: 'easeInOut' }}
                    />
                  </div>
                </div>
              )}
              <motion.button
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
                onClick={clearPreview}
                className="absolute top-4 right-4 p-2 rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
              >
                <X className="w-5 h-5" />
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
'''

with open(f'{components_dir}/ImageUploader.tsx', 'w') as f:
    f.write(image_uploader)
print('ImageUploader.tsx written')

# SimulationControls.tsx
simulation_controls = '''import { useState, useCallback, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Sliders, Palette, Ruler, Sparkles, Loader2 } from 'lucide-react'

interface SimulationParams {
  density: number
  hairlineAdjustment: number
  hairColor: string
}

interface SimulationControlsProps {
  params: SimulationParams
  onChange: (params: SimulationParams) => void
  onSimulate: () => void
  isLoading: boolean
}

const PRESET_COLORS = [
  '#0A0A0A', '#1A1A1A', '#2C1810', '#3D2314',
  '#4A3428', '#5C4033', '#6B4423', '#8B6914',
  '#A0522D', '#CD853F', '#D2691E', '#DEB887'
]

function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState(value)
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay)
    return () => clearTimeout(timer)
  }, [value, delay])
  return debouncedValue
}

export default function SimulationControls({ params, onChange, onSimulate, isLoading }: SimulationControlsProps) {
  const [localParams, setLocalParams] = useState(params)
  const debouncedParams = useDebounce(localParams, 300)

  useEffect(() => {
    onChange(debouncedParams)
  }, [debouncedParams, onChange])

  const handleChange = useCallback((updates: Partial<SimulationParams>) => {
    setLocalParams(prev => ({ ...prev, ...updates }))
  }, [])

  return (
    <div className="space-y-6">
      <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm">
        <h3 className="text-lg font-semibold mb-6 flex items-center gap-2">
          <Sliders className="w-5 h-5 text-medical-500" />
          Simulation Controls
        </h3>
        <div className="mb-8">
          <div className="flex items-center justify-between mb-3">
            <label className="flex items-center gap-2 text-sm font-medium text-slate-600 dark:text-slate-300">
              <Sparkles className="w-4 h-4" />
              Hair Density
            </label>
            <motion.span
              key={localParams.density}
              initial={{ scale: 1.2, color: '#0ea5e9' }}
              animate={{ scale: 1, color: 'inherit' }}
              className="text-sm font-bold tabular-nums"
            >
              {localParams.density} grafts/cm&sup2;
            </motion.span>
          </div>
          <div className="relative">
            <input
              type="range"
              min="10"
              max="80"
              value={localParams.density}
              onChange={(e) => handleChange({ density: Number(e.target.value) })}
              className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer accent-medical-500"
            />
            <div className="flex justify-between mt-2 text-xs text-slate-400">
              <span>10 (Sparse)</span>
              <span>45 (Natural)</span>
              <span>80 (Dense)</span>
            </div>
          </div>
        </div>
        <div className="mb-8">
          <div className="flex items-center justify-between mb-3">
            <label className="flex items-center gap-2 text-sm font-medium text-slate-600 dark:text-slate-300">
              <Ruler className="w-4 h-4" />
              Hairline Position
            </label>
            <motion.span
              key={localParams.hairlineAdjustment}
              initial={{ scale: 1.2, color: '#0ea5e9' }}
              animate={{ scale: 1, color: 'inherit' }}
              className="text-sm font-bold tabular-nums"
            >
              {localParams.hairlineAdjustment > 0 ? '+' : ''}{localParams.hairlineAdjustment}px
            </motion.span>
          </div>
          <div className="relative">
            <input
              type="range"
              min="-30"
              max="30"
              value={localParams.hairlineAdjustment}
              onChange={(e) => handleChange({ hairlineAdjustment: Number(e.target.value) })}
              className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer accent-medical-500"
            />
            <div className="flex justify-between mt-2 text-xs text-slate-400">
              <span>Lower (-30px)</span>
              <span>Default</span>
              <span>Higher (+30px)</span>
            </div>
          </div>
        </div>
        <div className="mb-6">
          <label className="flex items-center gap-2 text-sm font-medium text-slate-600 dark:text-slate-300 mb-3">
            <Palette className="w-4 h-4" />
            Hair Color
          </label>
          <div className="grid grid-cols-6 gap-2">
            {PRESET_COLORS.map((color) => (
              <motion.button
                key={color}
                whileHover={{ scale: 1.15 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => handleChange({ hairColor: color })}
                className={`w-10 h-10 rounded-xl shadow-sm transition-all ${
                  localParams.hairColor === color
                    ? 'ring-2 ring-medical-500 ring-offset-2 dark:ring-offset-slate-900 scale-110'
                    : 'hover:shadow-md'
                }`}
                style={{ backgroundColor: color }}
              />
            ))}
          </div>
          <div className="mt-3 flex items-center gap-2">
            <input
              type="color"
              value={localParams.hairColor}
              onChange={(e) => handleChange({ hairColor: e.target.value })}
              className="w-10 h-10 rounded-lg cursor-pointer"
            />
            <span className="text-xs text-slate-500 font-mono">{localParams.hairColor}</span>
          </div>
        </div>
      </div>
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={onSimulate}
        disabled={isLoading}
        className="w-full py-4 rounded-2xl bg-gradient-to-r from-medical-500 to-medical-600 text-white font-semibold shadow-lg shadow-medical-500/25 hover:shadow-xl hover:shadow-medical-500/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        {isLoading ? (
          <>
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
            >
              <Loader2 className="w-5 h-5" />
            </motion.div>
            Generating Simulation...
          </>
        ) : (
          <>
            <Sparkles className="w-5 h-5" />
            Generate Simulation
          </>
        )}
      </motion.button>
    </div>
  )
}
'''

with open(f'{components_dir}/SimulationControls.tsx', 'w') as f:
    f.write(simulation_controls)
print('SimulationControls.tsx written')

# AnalysisPanel.tsx
analysis_panel = '''import { useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import { Scan, AlertTriangle, CheckCircle, Ruler } from 'lucide-react'

interface AnalysisPanelProps {
  result: {
    success: boolean
    face_detected: boolean
    landmarks?: any
    hairline?: any
    face_shape?: string
    warning?: string
    scalp_mask_base64?: string
    landmark_overlay_base64?: string
    image_dimensions?: { width: number; height: number }
  } | null
  isLoading: boolean
}

export default function AnalysisPanel({ result, isLoading }: AnalysisPanelProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    if (result?.landmark_overlay_base64 && canvasRef.current) {
      const img = new Image()
      img.onload = () => {
        const canvas = canvasRef.current!
        canvas.width = img.width
        canvas.height = img.height
        const ctx = canvas.getContext('2d')
        if (ctx) {
          ctx.drawImage(img, 0, 0)
        }
      }
      img.src = `data:image/png;base64,${result.landmark_overlay_base64}`
    }
  }, [result])

  if (isLoading) {
    return (
      <div className="p-8 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
        <div className="flex flex-col items-center justify-center space-y-4">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ repeat: Infinity, duration: 2, ease: 'linear' }}
          >
            <Scan className="w-12 h-12 text-medical-500" />
          </motion.div>
          <p className="text-slate-500">Analyzing facial features...</p>
        </div>
      </div>
    )
  }

  if (!result) return null

  if (!result.success) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="p-6 rounded-2xl bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800"
      >
        <div className="flex items-center gap-3 text-red-600 dark:text-red-400">
          <AlertTriangle className="w-6 h-6" />
          <div>
            <h3 className="font-semibold">{result.error || 'Analysis Failed'}</h3>
            <p className="text-sm">{result.message || 'Please try with a different image.'}</p>
          </div>
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {result.warning && (
        <div className="p-4 rounded-xl bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 flex items-center gap-2 text-yellow-700 dark:text-yellow-400">
          <AlertTriangle className="w-5 h-5" />
          <span className="text-sm">{result.warning}</span>
        </div>
      )}

      <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <Scan className="w-5 h-5 text-medical-500" />
          Facial Analysis
        </h3>
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800">
            <div className="flex items-center gap-2 text-sm text-slate-500 mb-1">
              <CheckCircle className="w-4 h-4 text-green-500" />
              Face Detected
            </div>
            <p className="text-lg font-semibold">Yes</p>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800">
            <div className="flex items-center gap-2 text-sm text-slate-500 mb-1">
              <Ruler className="w-4 h-4 text-medical-500" />
              Face Shape
            </div>
            <p className="text-lg font-semibold capitalize">{result.face_shape || 'Unknown'}</p>
          </div>
        </div>
        {result.image_dimensions && (
          <p className="text-sm text-slate-500">
            Image: {result.image_dimensions.width} x {result.image_dimensions.height} px
          </p>
        )}
      </div>

      {result.landmark_overlay_base64 && (
        <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <h3 className="text-lg font-semibold mb-4">Landmark Detection</h3>
          <canvas
            ref={canvasRef}
            className="w-full rounded-xl"
            style={{ maxHeight: '400px' }}
          />
        </div>
      )}

      {result.scalp_mask_base64 && (
        <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <h3 className="text-lg font-semibold mb-4">Scalp Region</h3>
          <img
            src={`data:image/png;base64,${result.scalp_mask_base64}`}
            alt="Scalp mask"
            className="w-full rounded-xl"
            style={{ maxHeight: '400px' }}
          />
        </div>
      )}
    </motion.div>
  )
}
'''

with open(f'{components_dir}/AnalysisPanel.tsx', 'w') as f:
    f.write(analysis_panel)
print('AnalysisPanel.tsx written')

# GraftReport.tsx
graft_report = '''import { useEffect, useState } from 'react'
import { motion, useSpring, useTransform } from 'framer-motion'
import { Stethoscope, TrendingUp, AlertCircle } from 'lucide-react'

interface GraftReportProps {
  result: {
    success: boolean
    total_grafts: number
    scalp_area_cm2: number
    density_per_cm2: number
    breakdown?: Record<string, number>
    recommendations?: string[]
  } | null
  isLoading: boolean
}

function AnimatedCounter({ value }: { value: number }) {
  const [display, setDisplay] = useState(0)
  const spring = useSpring(0, { stiffness: 100, damping: 30 })
  const rounded = useTransform(spring, (v) => Math.round(v))

  useEffect(() => {
    spring.set(value)
  }, [value, spring])

  useEffect(() => {
    return rounded.on('change', (v) => setDisplay(v))
  }, [rounded])

  return <span>{display.toLocaleString()}</span>
}

export default function GraftReport({ result, isLoading }: GraftReportProps) {
  if (isLoading) {
    return (
      <div className="p-8 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
        <div className="flex items-center justify-center">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ repeat: Infinity, duration: 1.5, ease: 'linear' }}
          >
            <Stethoscope className="w-10 h-10 text-medical-500" />
          </motion.div>
        </div>
      </div>
    )
  }

  if (!result || !result.success) return null

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      <div className="p-6 rounded-2xl bg-gradient-to-br from-medical-500 to-medical-600 text-white">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <Stethoscope className="w-5 h-5" />
            Graft Estimation
          </h3>
          <TrendingUp className="w-5 h-5 opacity-60" />
        </div>
        <div className="text-4xl font-bold mb-2">
          <AnimatedCounter value={result.total_grafts} /> grafts
        </div>
        <p className="text-medical-100 text-sm">
          Based on {result.scalp_area_cm2} cm&sup2; scalp area at {result.density_per_cm2} grafts/cm&sup2; density
        </p>
      </div>

      {result.breakdown && (
        <div className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <h3 className="text-sm font-semibold text-slate-500 mb-4">Zone Breakdown</h3>
          <div className="space-y-3">
            {Object.entries(result.breakdown).map(([zone, count], i) => (
              <motion.div
                key={zone}
                initial={{ width: 0 }}
                animate={{ width: '100%' }}
                transition={{ delay: i * 0.1 }}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium capitalize">{zone}</span>
                  <span className="text-sm text-slate-500">{count} grafts</span>
                </div>
                <div className="w-full h-2 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${(count / result.total_grafts) * 100}%` }}
                    transition={{ delay: i * 0.1 + 0.2, duration: 0.8, ease: 'easeOut' }}
                    className="h-full bg-medical-500 rounded-full"
                  />
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {result.recommendations && result.recommendations.length > 0 && (
        <div className="p-6 rounded-2xl bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800">
          <h3 className="text-sm font-semibold text-blue-700 dark:text-blue-400 mb-3 flex items-center gap-2">
            <AlertCircle className="w-4 h-4" />
            Recommendations
          </h3>
          <ul className="space-y-2">
            {result.recommendations.map((rec, i) => (
              <li key={i} className="text-sm text-blue-600 dark:text-blue-300 flex items-start gap-2">
                <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-blue-400 shrink-0" />
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}
    </motion.div>
  )
}
'''

with open(f'{components_dir}/GraftReport.tsx', 'w') as f:
    f.write(graft_report)
print('GraftReport.tsx written')

# services/api.ts
api_ts = '''import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
  headers: {
    'Content-Type': 'multipart/form-data',
  },
})

export interface AnalysisResult {
  success: boolean
  face_detected: boolean
  landmarks?: any
  hairline?: any
  face_shape?: string
  warning?: string
  scalp_mask_base64?: string
  landmark_overlay_base64?: string
  image_dimensions?: { width: number; height: number }
  error?: string
  message?: string
}

export interface SimulationResult {
  success: boolean
  simulated_image_base64: string
  hair_mask_base64?: string
  parameters: {
    density: number
    hairline_adjustment: number
    hair_color: string
  }
  error?: string
  message?: string
}

export interface GraftResult {
  success: boolean
  total_grafts: number
  scalp_area_cm2: number
  density_per_cm2: number
  breakdown?: Record<string, number>
  recommendations?: string[]
  error?: string
  message?: string
}

export async function analyzeImage(file: File): Promise<AnalysisResult> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post('/analyze', formData)
  return res.data
}

export async function simulateHair(
  file: File,
  density: number,
  hairlineAdjustment: number,
  hairColor: string
): Promise<SimulationResult> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('density', String(density))
  formData.append('hairline_adjustment', String(hairlineAdjustment))
  formData.append('hair_color', hairColor)
  const res = await api.post('/simulate', formData)
  return res.data
}

export async function calculateGrafts(file: File, density: number): Promise<GraftResult> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('density', String(density))
  const res = await api.post('/grafts', formData)
  return res.data
}

export default api
'''

with open(f'{services_dir}/api.ts', 'w') as f:
    f.write(api_ts)
print('api.ts written')

print('All components written successfully!')

