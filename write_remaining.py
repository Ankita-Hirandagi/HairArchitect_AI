import os

# Hair simulation service
hair_simulation = '''import cv2
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class HairSimulationService:
    """Service for hair transplant simulation with realistic blending."""
    
    def __init__(self):
        self.blur_kernel_size = (15, 15)
        self.noise_intensity = 0.15
        
    def simulate_hair(self, image: np.ndarray, landmarks: List[Dict], 
                      hairline: Dict, density: float = 40.0,
                      hairline_adjustment: float = 0.0,
                      hair_color: str = "#2C1810") -> np.ndarray:
        """
        Generate realistic hair simulation on the given image.
        
        Args:
            image: Original face image (BGR)
            landmarks: Face landmarks
            hairline: Hairline geometry
            density: Hair density (10-80 grafts/cm²)
            hairline_adjustment: Vertical adjustment in pixels
            hair_color: Hex color string
        
        Returns:
            Simulated image with hair
        """
        h, w = image.shape[:2]
        result = image.copy()
        
        # Parse hair color
        color_bgr = self._hex_to_bgr(hair_color)
        
        # Adjust hairline position
        adjusted_hairline = self._adjust_hairline(hairline, hairline_adjustment, h, w)
        
        # Create scalp mask
        scalp_mask = self._create_scalp_mask(image, landmarks, adjusted_hairline)
        
        # Create hair texture
        hair_texture = self._create_hair_texture(
            h, w, color_bgr, density, adjusted_hairline
        )
        
        # Blend hair with original image
        result = self._blend_hair(result, hair_texture, scalp_mask)
        
        # Apply lighting correction
        result = self._match_lighting(result, image, scalp_mask)
        
        # Smooth edges
        result = self._smooth_edges(result, scalp_mask)
        
        return result
    
    def create_scalp_mask(self, image: np.ndarray, landmarks: List[Dict]) -> np.ndarray:
        """Create scalp region mask for visualization."""
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        
        # Get eyebrow positions for lower boundary
        try:
            left_brow_y = int(landmarks[105]["y"])
            right_brow_y = int(landmarks[334]["y"])
            brow_y = min(left_brow_y, right_brow_y)
        except (IndexError, KeyError):
            brow_y = int(h * 0.45)
        
        # Get forehead top points
        try:
            top_y = min(int(landmarks[10]["y"]), int(landmarks[338]["y"]))
        except (IndexError, KeyError):
            top_y = int(h * 0.15)
        
        # Get temple positions
        try:
            left_x = int(landmarks[127]["x"])
            right_x = int(landmarks[356]["x"])
        except (IndexError, KeyError):
            left_x = int(w * 0.2)
            right_x = int(w * 0.8)
        
        # Create scalp polygon
        pts = np.array([
            [left_x, top_y],
            [right_x, top_y],
            [right_x, brow_y],
            [left_x, brow_y]
        ])
        
        cv2.fillConvexPoly(mask, pts, 255)
        
        # Add color to mask for visualization
        mask_color = np.zeros_like(image)
        mask_color[mask > 0] = [0, 100, 255]  # Orange highlight
        
        # Blend with original
        alpha = 0.3
        result = cv2.addWeighted(image, 1.0, mask_color, alpha, 0)
        
        return result
    
    def get_hair_mask_only(self, image: np.ndarray, landmarks: List[Dict],
                           hairline: Dict, hairline_adjustment: float = 0.0) -> np.ndarray:
        """Generate mask-only view of hair region."""
        h, w = image.shape[:2]
        
        adjusted_hairline = self._adjust_hairline(hairline, hairline_adjustment, h, w)
        scalp_mask = self._create_scalp_mask(image, landmarks, adjusted_hairline)
        
        # Create colored mask
        mask_vis = np.zeros_like(image)
        mask_vis[scalp_mask > 0] = [100, 200, 255]
        
        return mask_vis
    
    def _adjust_hairline(self, hairline: Dict, adjustment: float, h: int, w: int) -> Dict:
        """Adjust hairline position."""
        adjusted = hairline.copy()
        adjusted["y"] = max(0, min(h * 0.35, adjusted["y"] + adjustment))
        
        if "points" in adjusted:
            new_points = []
            for pt in adjusted["points"]:
                new_points.append({
                    "x": pt["x"],
                    "y": max(0, min(h * 0.35, pt["y"] + adjustment))
                })
            adjusted["points"] = new_points
        
        return adjusted
    
    def _create_scalp_mask(self, image: np.ndarray, landmarks: List[Dict],
                           hairline: Dict) -> np.ndarray:
        """Create binary mask of scalp region."""
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.float32)
        
        # Get eyebrow positions for lower boundary
        try:
            left_brow_y = int(landmarks[105]["y"])
            right_brow_y = int(landmarks[334]["y"])
            brow_y = min(left_brow_y, right_brow_y)
        except (IndexError, KeyError):
            brow_y = int(h * 0.45)
        
        # Get hairline points
        hairline_points = hairline.get("points", [])
        if not hairline_points:
            # Default hairline
            hairline_y = hairline.get("y", h * 0.25)
            hairline_points = [
                {"x": w * 0.2, "y": hairline_y},
                {"x": w * 0.5, "y": hairline_y},
                {"x": w * 0.8, "y": hairline_y}
            ]
        
        # Create polygon from hairline to eyebrows
        pts = []
        for pt in hairline_points:
            pts.append([int(pt["x"]), int(pt["y"])])
        
        # Add points at eyebrow level
        pts.append([int(hairline_points[-1]["x"]), brow_y])
        pts.append([int(hairline_points[0]["x"]), brow_y])
        
        pts = np.array(pts)
        if len(pts) > 2:
            cv2.fillPoly(mask, [pts], 1.0)
        
        # Apply slight blur to edges
        mask = cv2.GaussianBlur(mask, (21, 21), 0)
        
        return mask
    
    def _create_hair_texture(self, h: int, w: int, color_bgr: Tuple[int, int, int],
                             density: float, hairline: Dict) -> np.ndarray:
        """Create realistic hair texture with noise and strand simulation."""
        texture = np.zeros((h, w, 3), dtype=np.uint8)
        texture[:] = color_bgr
        
        # Add noise to simulate individual strands
        noise = np.random.normal(0, self.noise_intensity * 50, (h, w, 3))
        noise = noise.astype(np.int16)
        
        texture = np.clip(texture.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        # Add directional streaks to simulate hair direction
        hairline_y = hairline.get("y", h * 0.25)
        streak_layer = np.zeros_like(texture)
        
        num_streaks = int(density * 5)
        for _ in range(num_streaks):
            # Random starting point near hairline
            x = np.random.randint(int(w * 0.2), int(w * 0.8))
            y_start = int(hairline_y + np.random.randint(0, 20))
            
            # Draw hair strand
            length = np.random.randint(30, 80)
            angle = np.random.uniform(-0.3, 0.3)
            
            for i in range(length):
                y = y_start + i
                x_off = int(x + i * np.sin(angle) * 0.5)
                if 0 <= x_off < w and 0 <= y < h:
                    streak_layer[y, x_off] = color_bgr
                    # Make strand slightly wider
                    if x_off + 1 < w:
                        streak_layer[y, x_off + 1] = color_bgr
        
        # Blend streaks with base texture
        texture = cv2.addWeighted(texture, 0.7, streak_layer, 0.3, 0)
        
        # Apply slight blur for realism
        texture = cv2.GaussianBlur(texture, (3, 3), 0)
        
        return texture
    
    def _blend_hair(self, image: np.ndarray, hair_texture: np.ndarray,
                    mask: np.ndarray) -> np.ndarray:
        """Alpha blend hair texture onto image using scalp mask."""
        mask_3ch = np.stack([mask] * 3, axis=-1)
        
        # Base blend
        blended = (image.astype(np.float32) * (1 - mask_3ch) + 
                   hair_texture.astype(np.float32) * mask_3ch)
        
        return blended.astype(np.uint8)
    
    def _match_lighting(self, result: np.ndarray, original: np.ndarray,
                        mask: np.ndarray) -> np.ndarray:
        """Match histogram of hair region to original image lighting."""
        mask_bool = mask > 0.1
        
        if not np.any(mask_bool):
            return result
        
        # Calculate mean colors
        orig_mean = np.mean(original[mask_bool], axis=0)
        res_mean = np.mean(result[mask_bool], axis=0)
        
        # Adjust result to match original brightness
        if res_mean[0] > 0 and res_mean[1] > 0 and res_mean[2] > 0:
            adjustment = orig_mean / res_mean
            adjustment = np.clip(adjustment, 0.7, 1.3)
            
            result_float = result.astype(np.float32)
            for c in range(3):
                result_float[:, :, c] *= adjustment[c]
            
            result = np.clip(result_float, 0, 255).astype(np.uint8)
        
        return result
    
    def _smooth_edges(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply Gaussian blur at mask edges for smooth transition."""
        # Create edge mask
        mask_uint8 = (mask * 255).astype(np.uint8)
        edges = cv2.Canny(mask_uint8, 50, 150)
        edges = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=1)
        
        # Blur image at edges
        blurred = cv2.GaussianBlur(image, self.blur_kernel_size, 0)
        
        edge_mask = (edges > 0).astype(np.float32)
        edge_mask = cv2.GaussianBlur(edge_mask, (21, 21), 0)
        edge_mask_3ch = np.stack([edge_mask] * 3, axis=-1)
        
        result = (image.astype(np.float32) * (1 - edge_mask_3ch) + 
                  blurred.astype(np.float32) * edge_mask_3ch)
        
        return result.astype(np.uint8)
    
    def _hex_to_bgr(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to BGR tuple."""
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return (b, g, r)
'''

with open('c:/Users/hp/Desktop/hairr/backend/services/hair_simulation.py', 'w') as f:
    f.write(hair_simulation)
print('hair_simulation.py written')

# App.tsx
app_tsx = '''import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Sparkles, Moon, Sun, Brain, Shield, Zap } from 'lucide-react'
import ImageUploader from './components/ImageUploader'
import SimulationControls from './components/SimulationControls'
import AnalysisPanel from './components/AnalysisPanel'
import BeforeAfter from './components/BeforeAfter'
import GraftReport from './components/GraftReport'
import { analyzeImage, simulateHair, calculateGrafts } from './services/api'

interface SimulationParams {
  density: number
  hairlineAdjustment: number
  hairColor: string
}

function App() {
  const [darkMode, setDarkMode] = useState(true)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [simulationResult, setSimulationResult] = useState<any>(null)
  const [graftResult, setGraftResult] = useState<any>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [isSimulating, setIsSimulating] = useState(false)
  const [isCalculatingGrafts, setIsCalculatingGrafts] = useState(false)
  const [params, setParams] = useState<SimulationParams>({
    density: 45,
    hairlineAdjustment: 0,
    hairColor: '#2C1810',
  })

  const toggleDarkMode = () => setDarkMode(!darkMode)

  const handleUpload = useCallback(async (file: File, preview: string) => {
    setUploadedFile(file)
    setPreviewUrl(preview)
    setAnalysisResult(null)
    setSimulationResult(null)
    setGraftResult(null)

    setIsAnalyzing(true)
    try {
      const result = await analyzeImage(file)
      setAnalysisResult(result)

      if (result.success && result.face_detected) {
        // Auto-calculate grafts
        setIsCalculatingGrafts(true)
        const graftRes = await calculateGrafts(file, params.density)
        setGraftResult(graftRes)
        setIsCalculatingGrafts(false)
      }
    } catch (err) {
      console.error('Analysis error:', err)
      setAnalysisResult({ success: false, error: 'Connection error', message: 'Failed to connect to analysis server.' })
    } finally {
      setIsAnalyzing(false)
    }
  }, [params.density])

  const handleSimulate = useCallback(async () => {
    if (!uploadedFile) return
    setIsSimulating(true)
    try {
      const result = await simulateHair(
        uploadedFile,
        params.density,
        params.hairlineAdjustment,
        params.hairColor
      )
      setSimulationResult(result)
    } catch (err) {
      console.error('Simulation error:', err)
    } finally {
      setIsSimulating(false)
    }
  }, [uploadedFile, params])

  return (
    <div className={darkMode ? 'dark' : ''}>
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 transition-colors duration-300">
        {/* Header */}
        <header className="sticky top-0 z-50 backdrop-blur-lg bg-white/80 dark:bg-slate-950/80 border-b border-slate-200 dark:border-slate-800">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center gap-2"
            >
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-medical-500 to-medical-600 flex items-center justify-center shadow-lg shadow-medical-500/20">
                <Brain className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold bg-gradient-to-r from-medical-600 to-medical-500 bg-clip-text text-transparent">
                HairArchitect AI
              </span>
            </motion.div>

            <div className="flex items-center gap-4">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={toggleDarkMode}
                className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
              >
                {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
              </motion.button>
            </div>
          </div>
        </header>

        {/* Hero */}
        <section className="relative overflow-hidden py-20 px-4">
          <div className="absolute inset-0 bg-gradient-to-b from-medical-500/5 to-transparent dark:from-medical-500/10" />
          <div className="max-w-4xl mx-auto text-center relative">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8 }}
            >
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-medical-50 dark:bg-medical-900/30 text-medical-600 dark:text-medical-400 text-sm font-medium mb-6 border border-medical-200 dark:border-medical-800">
                <Sparkles className="w-4 h-4" />
                AI-Powered Hair Transplant Simulation
              </div>
              <h1 className="text-4xl sm:text-6xl font-bold text-slate-900 dark:text-white mb-6 leading-tight">
                Visualize Your New{' '}
                <span className="bg-gradient-to-r from-medical-500 to-medical-600 bg-clip-text text-transparent">
                  Hairline
                </span>
              </h1>
              <p className="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto mb-10">
                Upload your photo and our AI will design a natural hairline, simulate
                realistic hair growth, and calculate precise graft estimates for your procedure.
              </p>
            </motion.div>

            {/* Features */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="grid grid-cols-3 gap-4 max-w-lg mx-auto mb-12"
            >
              {[
                { icon: Brain, label: 'AI Analysis' },
                { icon: Shield, label: 'Secure' },
                { icon: Zap, label: 'Real-time' },
              ].map((feature, i) => (
                <motion.div
                  key={feature.label}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + i * 0.1 }}
                  className="flex flex-col items-center gap-2 p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm"
                >
                  <feature.icon className="w-6 h-6 text-medical-500" />
                  <span className="text-sm font-medium text-slate-700 dark:text-slate-300">{feature.label}</span>
                </motion.div>
              ))}
            </motion.div>

            {/* Upload */}
            <ImageUploader onUpload={handleUpload} isLoading={isAnalyzing} />
          </div>
        </section>

        {/* Results */}
        <AnimatePresence>
          {analysisResult && (
            <motion.section
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="py-12 px-4"
            >
              <div className="max-w-7xl mx-auto">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  {/* Analysis */}
                  <div className="lg:col-span-2 space-y-6">
                    <AnalysisPanel result={analysisResult} isLoading={isAnalyzing} />

                    {/* Simulation Result */}
                    {simulationResult?.success && previewUrl && (
                      <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                      >
                        <BeforeAfter
                          beforeImage={previewUrl}
                          afterImage={simulationResult.simulated_image_base64}
                          maskImage={simulationResult.hair_mask_base64}
                        />
                      </motion.div>
                    )}
                  </div>

                  {/* Controls */}
                  <div className="space-y-6">
                    {analysisResult?.face_detected && (
                      <SimulationControls
                        params={params}
                        onChange={setParams}
                        onSimulate={handleSimulate}
                        isLoading={isSimulating}
                      />
                    )}
                    <GraftReport result={graftResult} isLoading={isCalculatingGrafts} />
                  </div>
                </div>
              </div>
            </motion.section>
          )}
        </AnimatePresence>

        {/* Footer */}
        <footer className="py-8 px-4 border-t border-slate-200 dark:border-slate-800">
          <div className="max-w-7xl mx-auto text-center text-sm text-slate-500">
            <p>HairArchitect AI - Advanced hair transplant simulation technology</p>
          </div>
        </footer>
      </div>
    </div>
  )
}

export default App
'''

with open('c:/Users/hp/Desktop/hairr/frontend/src/App.tsx', 'w') as f:
    f.write(app_tsx)
print('App.tsx written')

# index.css
index_css = '''@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --medical-50: #f0f9ff;
    --medical-100: #e0f2fe;
    --medical-200: #bae6fd;
    --medical-300: #7dd3fc;
    --medical-400: #38bdf8;
    --medical-500: #0ea5e9;
    --medical-600: #0284c7;
    --medical-700: #0369a1;
    --medical-800: #075985;
    --medical-900: #0c4a6e;
  }

  .dark {
    --medical-50: #0c4a6e;
    --medical-100: #075985;
    --medical-200: #0369a1;
    --medical-300: #0284c7;
    --medical-400: #0ea5e9;
    --medical-500: #38bdf8;
    --medical-600: #7dd3fc;
    --medical-700: #bae6fd;
    --medical-800: #e0f2fe;
    --medical-900: #f0f9ff;
  }

  body {
    @apply antialiased;
  }
}

@layer utilities {
  .bg-medical-50 { background-color: var(--medical-50); }
  .bg-medical-100 { background-color: var(--medical-100); }
  .bg-medical-200 { background-color: var(--medical-200); }
  .bg-medical-500 { background-color: var(--medical-500); }
  .bg-medical-600 { background-color: var(--medical-600); }
  .bg-medical-900 { background-color: var(--medical-900); }
  .text-medical-400 { color: var(--medical-400); }
  .text-medical-500 { color: var(--medical-500); }
  .text-medical-600 { color: var(--medical-600); }
  .border-medical-200 { border-color: var(--medical-200); }
  .border-medical-400 { border-color: var(--medical-400); }
  .border-medical-500 { border-color: var(--medical-500); }
  .border-medical-800 { border-color: var(--medical-800); }
  .ring-medical-500 { --tw-ring-color: var(--medical-500); }
  .accent-medical-500 { accent-color: var(--medical-500); }
  .shadow-medical-500\/20 { --tw-shadow-color: color-mix(in srgb, var(--medical-500) 20%, transparent); }
  .shadow-medical-500\/25 { --tw-shadow-color: color-mix(in srgb, var(--medical-500) 25%, transparent); }
  .shadow-medical-500\/30 { --tw-shadow-color: color-mix(in srgb, var(--medical-500) 30%, transparent); }
  .from-medical-500 { --tw-gradient-from: var(--medical-500); }
  .from-medical-100 { --tw-gradient-from: var(--medical-100); }
  .to-medical-600 { --tw-gradient-to: var(--medical-600); }
  .to-medical-200 { --tw-gradient-to: var(--medical-200); }
}

/* Custom scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  @apply bg-slate-100 dark:bg-slate-900;
}

::-webkit-scrollbar-thumb {
  @apply bg-slate-300 dark:bg-slate-700 rounded-full;
}

::-webkit-scrollbar-thumb:hover {
  @apply bg-slate-400 dark:bg-slate-600;
}

/* Range slider styling */
input[type="range"] {
  -webkit-appearance: none;
  appearance: none;
  background: transparent;
  cursor: pointer;
}

input[type="range"]::-webkit-slider-runnable-track {
  @apply h-2 rounded-lg;
  background: linear-gradient(to right, var(--medical-500), var(--medical-600));
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  @apply w-5 h-5 rounded-full bg-white border-2 shadow-md;
  border-color: var(--medical-500);
  margin-top: -6px;
}

input[type="range"]::-moz-range-track {
  @apply h-2 rounded-lg;
  background: linear-gradient(to right, var(--medical-500), var(--medical-600));
}

input[type="range"]::-moz-range-thumb {
  @apply w-5 h-5 rounded-full bg-white border-2 shadow-md;
  border-color: var(--medical-500);
}
'''

with open('c:/Users/hp/Desktop/hairr/frontend/src/index.css', 'w') as f:
    f.write(index_css)
print('index.css written')

# tailwind.config.js
tailwind_config = '''/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        medical: {
          50: 'var(--medical-50)',
          100: 'var(--medical-100)',
          200: 'var(--medical-200)',
          300: 'var(--medical-300)',
          400: 'var(--medical-400)',
          500: 'var(--medical-500)',
          600: 'var(--medical-600)',
          700: 'var(--medical-700)',
          800: 'var(--medical-800)',
          900: 'var(--medical-900)',
        },
      },
    },
  },
  plugins: [],
}
'''

with open('c:/Users/hp/Desktop/hairr/frontend/tailwind.config.js', 'w') as f:
    f.write(tailwind_config)
print('tailwind.config.js written')

# index.html
index_html = '''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>HairArchitect AI - Virtual Hair Transplant Simulation</title>
    <meta name="description" content="AI-powered virtual hair transplant simulation and surgical planning. Upload your photo and visualize your new hairline." />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
'''

with open('c:/Users/hp/Desktop/hairr/frontend/index.html', 'w') as f:
    f.write(index_html)
print('index.html written')

print('All remaining files written!')
'''

