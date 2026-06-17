# HairArchitect AI

AI-powered virtual hair transplant simulation and surgical planning application.

## Features

- **AI Facial Analysis**: MediaPipe Face Mesh (468 landmarks) for precise facial geometry
- **Hairline Design**: Golden ratio-based hairline calculation with dynamic adjustment
- **Realistic Hair Simulation**: Multi-layer alpha blending, directional strand generation, noise texture, histogram matching, and edge smoothing
- **Graft Estimation**: Precise calculations with zone breakdown (Hairline, Mid-Scalp, Crown) and surgical recommendations
- **Interactive Controls**: Density, hairline position, hair color, and hairstyle sliders with real-time preview
- **Before/After Comparison**: Drag-to-compare slider with mask view and downloadable results
- **Simulation History**: Session-persisted history of previous simulations with thumbnails
- **Result Viewer**: Zoom/pan canvas with fullscreen support and one-click download
- **Premium UI**: Dark/light mode, Framer Motion animations, responsive design, toast notifications

## Tech Stack

**Frontend**: React 18 + Vite + TypeScript + Tailwind CSS + Framer Motion + Sonner
**Backend**: FastAPI + OpenCV + MediaPipe + NumPy

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- (Optional) Replicate API token for AI-enhanced hair generation

### Backend

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

The API will be available at `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app will be available at `http://localhost:5173`

### Environment Variables (Optional)

For AI-enhanced hair generation via Replicate Stable Diffusion:

```bash
export REPLICATE_API_TOKEN="your_token_here"
```

Get your token at [https://replicate.com/account/api-tokens](https://replicate.com/account/api-tokens)

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/analyze` | POST | Analyze face image (landmarks, hairline, scalp mask) |
| `/simulate` | POST | Generate hair simulation |
| `/grafts` | POST | Calculate graft estimates |

## Generating Test Images

```bash
python generate_test_images.py
```

This creates synthetic face images in `./test_images/`:
- `test_normal.jpg` — Normal hairline with full coverage
- `test_receding.jpg` — M-shaped receding hairline
- `test_high.jpg` — High hairline with large forehead
- `test_side_loss.jpg` — Temple recession on one side

## Project Structure

```
/backend
  app.py                    # FastAPI main application
  requirements.txt          # Python dependencies
  /services
    face_detection.py       # MediaPipe landmark detection (468 points)
    hair_simulation.py      # Hair simulation engine (OpenCV fallback)
    ai_hair_generator.py    # Replicate SDXL integration + enhanced fallback
    graft_calc.py           # Graft estimation logic

/frontend
  src/
    App.tsx                 # Main application
    main.tsx                # Entry point
    index.css               # Tailwind + custom styles
    /components
      ImageUploader.tsx     # Drag & drop upload with camera
      SimulationControls.tsx # Parameter sliders with debounce
      AnalysisPanel.tsx     # Analysis results + landmark visualization
      BeforeAfter.tsx       # Split view comparison
      GraftReport.tsx       # Graft estimation report
      HistoryPanel.tsx      # Simulation history sidebar
      ResultViewer.tsx      # Zoom/pan result viewer
    /services
      api.ts                # Typed API client + history helpers

test_images/                # Generated test faces
generate_test_images.py     # Test image generator
```

## Edge Cases Handled

- **No face detected** → Clear error toast with retry guidance
- **Multiple faces** → Automatically selects largest face
- **Blurry images** → Warning toast with proceed option
- **Backend failures** → Graceful error handling with retry
- **Image validation** → Format (JPEG/PNG) and size (<10MB) checks
- **Corrupted images** → Safe decode with descriptive error

## Performance Optimizations

- Async FastAPI endpoints
- Image resize to max 1024px before MediaPipe processing
- LRU in-memory cache for simulation results (50 entries)
- Debounced API calls for real-time slider updates
- Session storage for simulation history

## Troubleshooting

### Frontend build errors

```bash
cd frontend
npm install  # Ensure all deps are installed
npx tsc --noEmit  # Type-check without emitting
```

### Backend import errors

Ensure you're in the `backend` directory when running `python app.py`, or set:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"
```

### Hair not visible in simulation

Check `backend/debug/` for generated debug images. The fallback generator saves:
- `debug_fallback_mask.png` — Scalp mask
- `debug_fallback_original.png` — Original resized image
- `debug_fallback_result.png` — Final blended result

If the mask has no white pixels, the face landmarks may not be detected correctly.

### MediaPipe not detecting faces on synthetic test images

Synthetic images may not have enough facial texture for MediaPipe. Use real photographs for best results, or adjust the test image generator to add more facial detail.

## License

MIT

