content = r"""import { useState, useRef, useCallback } from 'react'
import { motion } from 'framer-motion'
import { GitCompare, Download } from 'lucide-react'

interface BeforeAfterProps {
  beforeImage: string
  afterImage: string
}

export default function BeforeAfter({ beforeImage, afterImage }: BeforeAfterProps) {
  const [sliderPosition, setSliderPosition] = useState(50)
  const containerRef = useRef<HTMLDivElement>(null)
  const isDragging = useRef(false)

  const handleMove = useCallback((clientX: number) => {
    if (!containerRef.current) return
    const rect = containerRef.current.getBoundingClientRect()
    const x = Math.max(0, Math.min(clientX - rect.left, rect.width))
    setSliderPosition((x / rect.width) * 100)
  }, [])

  const handleMouseDown = () => { isDragging.current = true }
  const handleMouseUp = () => { isDragging.current = false }
  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging.current) handleMove(e.clientX)
  }
  const handleTouchMove = (e: React.TouchEvent) => {
    handleMove(e.touches[0].clientX)
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          <GitCompare className="w-5 h-5 text-medical-500" />
          Before & After
        </h3>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => {
            const link = document.createElement('a')
            link.href = afterImage
            link.download = 'hair-simulation.png'
            link.target = '_blank'
            link.click()
          }}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors text-sm font-medium"
        >
          <Download className="w-4 h-4" />
          Download
        </motion.button>
      </div>

      <div
        ref={containerRef}
        className="relative rounded-2xl overflow-hidden cursor-ew-resize select-none shadow-2xl"
        onMouseDown={handleMouseDown}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onMouseMove={handleMouseMove}
        onTouchStart={handleMouseDown}
        onTouchEnd={handleMouseUp}
        onTouchMove={handleTouchMove}
      >
        <div className="relative aspect-[4/3]">
          <img
            src={beforeImage}
            alt="Before"
            className="absolute inset-0 w-full h-full object-cover"
            draggable={false}
          />
          <div
            className="absolute inset-0 overflow-hidden"
            style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
          >
            <img
              src={afterImage}
              alt="After"
              className="absolute inset-0 w-full h-full object-cover"
              draggable={false}
            />
          </div>

          <div
            className="absolute top-0 bottom-0 w-1 bg-white shadow-lg cursor-ew-resize"
            style={{ left: `${sliderPosition}%`, transform: 'translateX(-50%)' }}
          >
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-white shadow-lg flex items-center justify-center">
              <GitCompare className="w-5 h-5 text-medical-500" />
            </div>

          <div className="absolute top-4 left-4 px-3 py-1 rounded-full bg-black/50 text-white text-sm font-medium backdrop-blur-sm">
            Before
          </div>
          <div className="absolute top-4 right-4 px-3 py-1 rounded-full bg-medical-500/80 text-white text-sm font-medium backdrop-blur-sm">
            After
          </div>
      </div>
  )
}
"""

with open('frontend/src/components/BeforeAfter.tsx', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
