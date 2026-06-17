# -*- coding: utf-8 -*-
content = r"""import { useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import { Scan, AlertTriangle, CheckCircle, Ruler } from 'lucide-react'
import type { AnalysisResult } from '../services/api'

interface AnalysisPanelProps {
  result: AnalysisResult | null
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
      <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800">
        <div className="flex flex-col items-center justify-center space-y-4">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ repeat: Infinity, duration: 2, ease: 'linear' }}
          >
            <Scan className="w-12 h-12 text-blue-500" />
          </motion.div>
          <p className="text-slate-400">Analyzing facial features...</p>
        </div>
    )
  }

  if (!result) return null

  if (!result.success) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="p-6 rounded-2xl bg-red-900/20 border border-red-800/50"
      >
        <div className="flex items-center gap-3 text-red-400">
          <AlertTriangle className="w-6 h-6" />
          <div>
            <h3 className="font-semibold">{result.error || 'Analysis Failed'}</h3>
            <p className="text-sm text-red-300">{result.message || 'Please try with a different image.'}</p>
          </div>
      </motion.div>
    )
  }

  const r = result

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {r.warning && (
        <div className="p-4 rounded-xl bg-yellow-900/20 border border-yellow-800/50 flex items-center gap-2 text-yellow-400">
          <AlertTriangle className="w-5 h-5" />
          <span className="text-sm">{r.warning}</span>
        </div>
      )}

      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2 text-white">
          <Scan className="w-5 h-5 text-blue-500" />
          Facial Analysis
        </h3>
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700">
            <div className="flex items-center gap-2 text-sm text-slate-400 mb-1">
              <CheckCircle className="w-4 h-4 text-green-500" />
              Face Detected
            </div>
            <p className="text-lg font-semibold text-white">Yes</p>
          </div>
          <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700">
            <div className="flex items-center gap-2 text-sm text-slate-400 mb-1">
              <Ruler className="w-4 h-4 text-blue-500" />
              Face Shape
            </div>
            <p className="text-lg font-semibold text-white capitalize">{r.face_shape || 'Unknown'}</p>
          </div>
        {r.image_dimensions && (
          <p className="text-sm text-slate-500">
            Image: {r.image_dimensions.width} x {r.image_dimensions.height} px
          </p>
        )}
      </div>

      {r.landmark_overlay_base64 && (
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
          <h3 className="text-lg font-semibold mb-4 text-white">Landmark Detection</h3>
          <img
            src={`data:image/png;base64,${r.landmark_overlay_base64}`}
            alt="Detected facial landmarks"
            className="w-full rounded-xl"
            style={{ maxHeight: '400px', objectFit: 'contain' }}
          />
          <p className="text-xs text-slate-500 mt-2">
            Green dots: 468 MediaPipe landmarks. Blue outline: forehead region.
          </p>
        </div>
      )}

      {r.scalp_mask_base64 && (
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
          <h3 className="text-lg font-semibold mb-4 text-white">Scalp Region</h3>
          <img
            src={`data:image/png;base64,${r.scalp_mask_base64}`}
            alt="Scalp mask"
            className="w-full rounded-xl"
            style={{ maxHeight: '400px', objectFit: 'contain' }}
          />
        </div>
      )}
    </motion.div>
  )
}
"""

with open(r'c:\Users\hp\Desktop\hairr\frontend\src\components\AnalysisPanel.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed AnalysisPanel.tsx written successfully")
