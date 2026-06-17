# HairArchitect AI - Project Report

## Table of Contents
1. Project Overview
2. Software and Technologies Used
3. Project Architecture
4. Image Analysis Process
5. Hair Generation Process
6. API Endpoints
7. Frontend Architecture
8. Data Flow
9. Configuration and Environment
10. Conclusion

---

## 1. Project Overview

**Project Name:** HairArchitect AI  
**Version:** 5.0.0  
**Description:** AI-powered virtual hair transplant simulation using computer vision and procedural hair generation.

HairArchitect AI is a web application that allows users to upload photos of themselves and simulate hair transplant results. The system analyzes facial features, calculates graft requirements, and generates realistic hair visualizations using computer vision techniques.

---

## 2. Software and Technologies Used

### Backend Technologies

#### Core Framework
- **FastAPI (v0.115.0)** - Modern, fast web framework for building APIs with Python
- **Uvicorn (v0.32.0)** - ASGI server for running FastAPI applications
- **Python (v3.x)** - Primary programming language

#### Computer Vision & AI
- **OpenCV (v4.10.0.84)** - Computer vision library for image processing
- **MediaPipe (v0.10.18)** - Google's ML framework for face detection and segmentation
  - Face Mesh for 468 facial landmark detection
  - Selfie Segmentation for person/background separation
- **NumPy (v1.26.4)** - Numerical computing library for array operations
- **Pillow (v10.4.0)** - Python Imaging Library for image manipulation
- **scikit-image (v0.24.0)** - Image processing algorithms

#### API & Networking
- **Replicate (v0.34.1)** - Python client for Replicate API (Stable Diffusion integration)
- **Requests (v2.32.3)** - HTTP library for API calls
- **python-multipart (v0.0.17)** - Multipart form data handling

#### Configuration
- **python-dotenv (v1.0.1)** - Environment variable management from .env files

### Frontend Technologies

#### Core Framework
- **React (v18.2.0)** - UI library for building user interfaces
- **TypeScript (v5.2.2)** - Type-safe JavaScript superset
- **Vite (v5.0.8)** - Fast build tool and dev server

#### UI Components & Styling
- **TailwindCSS (v3.4.0)** - Utility-first CSS framework
- **Framer Motion (v10.16.16)** - Animation library for React
- **Lucide React (v0.294.0)** - Icon library
- **Sonner (v1.2.4)** - Toast notification library
- **React Dropzone (v14.2.3)** - File upload component

#### Data Visualization
- **Recharts (v2.10.3)** - Chart library for data visualization

#### Utilities
- **Axios (v1.6.2)** - HTTP client for API requests
- **clsx (v2.0.0)** - Utility for constructing className strings
- **tailwind-merge (v2.2.0)** - Utility for merging Tailwind classes

#### Build Tools
- **PostCSS (v8.4.32)** - CSS transformation tool
- **Autoprefixer (v10.4.16)** - CSS vendor prefixing
- **@vitejs/plugin-react (v4.2.1)** - Vite plugin for React

---

## 3. Project Architecture

### Directory Structure

```
hairr/
├── backend/
│   ├── app.py                    # Main FastAPI application
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Environment variables
│   ├── .env.example              # Environment template
│   ├── generate_hair_assets.py   # Hair texture generation script
│   ├── assets/
│   │   └── hair_textures/        # Pre-generated hair texture PNGs
│   ├── debug/                    # Debug output images
│   ├── services/
│   │   ├── face_detection.py     # Face landmark detection
│   │   ├── hair_simulation.py    # Hair simulation logic
│   │   ├── graft_calc.py         # Graft calculation
│   │   └── ai_hair_generator.py  # AI hair generation
│   └── venv/                     # Python virtual environment
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Main React component
│   │   ├── components/          # React components
│   │   └── services/
│   │       └── api.ts           # API integration
│   ├── package.json            # Node dependencies
│   ├── tailwind.config.js      # Tailwind configuration
│   └── vite.config.ts          # Vite configuration
└── README.md
```

### Backend Services

#### 1. FaceDetectionService (`services/face_detection.py`)
- **Purpose:** Detects facial landmarks using MediaPipe Face Mesh
- **Key Functions:**
  - `detect_landmarks()` - Detects 468 facial landmarks
  - `_calculate_hairline_curve()` - Computes natural hairline geometry
  - `_calculate_face_proportions()` - Analyzes face shape and dimensions
  - `classify_face_shape()` - Determines face shape (oval, round, square, etc.)
  - `detect_blur()` - Checks image quality using Laplacian variance

#### 2. HairSimulationService (`services/hair_simulation.py`)
- **Purpose:** Handles hair simulation logic (currently delegates to AI)
- **Key Functions:**
  - `simulate_hair()` - Main hair simulation entry point
  - `_generate_procedural_hair()` - Procedural hair generation (legacy)
  - `_warp_hair_to_face()` - Warps hair texture to face shape
  - `_match_lighting()` - Adjusts hair lighting to match image
  - `_build_alpha_mask()` - Creates alpha blending mask

#### 3. GraftCalculationService (`services/graft_calc.py`)
- **Purpose:** Calculates hair graft requirements for transplant
- **Key Functions:**
  - `calculate_grafts()` - Computes graft count based on balding area
  - `_calculate_norwood_scale()` - Determines Norwood scale classification
  - `_estimate_grafts_per_cm2()` - Estimates graft density needed

#### 4. AI Hair Generator (`services/ai_hair_generator.py`)
- **Purpose:** Generates hair using procedural strand drawing
- **Key Functions:**
  - `create_head_mask()` - Generates scalp mask using MediaPipe Selfie Segmentation
  - `generate_fallback_hair_local()` - Draws individual hair strands as lines
  - `draw_hair_strand()` - Draws a single curved hair strand
  - `_hex_to_color_name()` - Maps hex colors to hair color names

---

## 4. Image Analysis Process

### Step 1: Image Upload and Preprocessing

1. **User uploads image** via frontend React Dropzone component
2. **Image sent to backend** via POST request to `/analyze` endpoint
3. **Image validation:**
   - Check if file is valid image format
   - Resize if too large (max 1024px dimension)
   - Convert to RGB format for MediaPipe processing

### Step 2: Face Detection

**Technology:** MediaPipe Face Mesh (468 landmark points)

**Process:**
```python
# Initialize Face Mesh
face_mesh = mp.solutions.face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=5,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

# Process image
results = face_mesh.process(rgb_image)
```

**Key Landmarks Detected:**
- Forehead top (landmarks 10, 338)
- Temples (landmarks 127, 356)
- Chin (landmark 152)
- Nose tip (landmark 1)
- Eye corners (landmarks 33, 263)
- Eyebrow points (landmarks 70, 105, 300, 334)

**Face Selection Logic:**
- If multiple faces detected, selects the largest face by bounding box area
- Converts normalized landmark coordinates (0-1) to pixel coordinates

### Step 3: Facial Analysis

**Calculations Performed:**

1. **Face Proportions:**
   - Face width (temple to temple)
   - Face height (chin to forehead)
   - Forehead height
   - Eye spacing
   - Nose length

2. **Hairline Calculation:**
   - Uses bezier curves to create natural hairline shape
   - Takes into account temple positions and forehead geometry
   - Adjusts based on detected hairline if present

3. **Face Shape Classification:**
   - Analyzes width-to-height ratio
   - Classifies as: oval, round, square, heart, oblong, diamond
   - Used for personalized recommendations

4. **Image Quality Check:**
   - Laplacian variance to detect blur
   - Warns user if image is too blurry for accurate analysis

### Step 4: Scalp Mask Generation

**Technology:** MediaPipe Selfie Segmentation

**Process:**
```python
# Initialize Selfie Segmentation
segmentor = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1)

# Process image
result = segmentor.process(rgb_image)
seg_mask = result.segmentation_mask  # 0.0 = background, 1.0 = person

# Create binary mask
person_mask = (seg_mask > 0.5).astype(np.uint8) * 255
```

**Mask Refinement:**
1. **Cutoff at forehead level** (38% of image height) - leaves forehead gap
2. **Curved hairline at top** - creates natural hairline shape using sine wave
3. **Gaussian blur** (31x31 kernel) - smooths edges for natural transition
4. **Thresholding** - converts to clean binary mask

**Output:** Binary mask where white (255) = scalp region, black (0) = face/body

---

## 5. Hair Generation Process

### Current Implementation: Procedural Strand Drawing

**Method:** Individual hair strands drawn as curved lines directly on image

#### Step 1: Style Parameter Selection

Different hairstyles have different parameters:
```python
style_params = {
    'buzz': {'strand_count': 4000, 'length': 8, 'thickness': 1, 'wave': 0.02},
    'short': {'strand_count': 6000, 'length': 25, 'thickness': 1, 'wave': 0.08},
    'medium': {'strand_count': 8000, 'length': 45, 'thickness': 1, 'wave': 0.12},
    'long': {'strand_count': 10000, 'length': 70, 'thickness': 1, 'wave': 0.15},
    'transplant': {'strand_count': 7000, 'length': 30, 'thickness': 1, 'wave': 0.10},
    'dense': {'strand_count': 10000, 'length': 35, 'thickness': 1, 'wave': 0.08},
}
```

#### Step 2: Color Parsing

Hex color (e.g., #2C1810) converted to BGR format for OpenCV:
```python
hex_color = hair_color.lstrip('#')
r = int(hex_color[0:2], 16)
g = int(hex_color[2:4], 16)
b = int(hex_color[4:6], 16)
bgr_color = (b, g, r)
```

#### Step 3: Strand Drawing Process

For each strand (4,000-10,000 strands depending on style):

1. **Random Position Selection:**
   - Pick random point within scalp mask region
   - Ensures hair only grows on scalp, not face

2. **Strand Geometry:**
   - **Length:** Random between half and full style length
   - **Angle:** Random between -0.4 to 0.4 radians (natural spread)
   - **Wave:** Sine wave variation for natural curve

3. **Strand Drawing Algorithm:**
```python
def draw_hair_strand(img, start_x, start_y, length, angle, color, thickness, wave):
    points = [(start_x, start_y)]
    seg_len = 3
    num_segs = max(2, length // seg_len)
    
    for i in range(1, num_segs + 1):
        # Add wave variation
        wave_offset = wave * np.sin(i * 0.5 + random(-0.15, 0.15))
        seg_angle = angle + wave_offset
        
        # Calculate next point
        dx = int(seg_len * np.sin(seg_angle))
        dy = int(seg_len * np.cos(seg_angle))
        cx += dx
        cy += dy
        
        points.append((cx, cy))
    
    # Draw as connected line segments
    for i in range(len(points) - 1):
        cv2.line(img, points[i], points[i+1], color, thickness, cv2.LINE_AA)
```

4. **Color Gradient (Optional):**
   - Strands lighten from root to tip (30 value increase)
   - Creates depth and realism
   - Thickness tapers slightly towards tip

#### Step 4: Highlight Strands

- 8% of strands are lighter (highlight color)
- Simulates light reflection on hair
- Adds visual depth and shine

#### Step 5: Output Generation

- Result saved as debug image
- Encoded to base64 PNG
- Returned as data URL for frontend display

### Alternative Implementation: AI Generation (Replicate)

**Note:** Currently not active due to API issues, but architecture exists

**Method:** Stable Diffusion Inpainting via Replicate API

**Process:**
1. Encode image and mask to base64
2. Send to Replicate API with prompt:
   ```
   "ultra realistic hair transplant, natural hairline, dense hair, 
   photorealistic, 4k, [hairstyle], [hair color]"
   ```
3. API generates inpainted image with AI hair
4. Return generated image as base64 data URL

**Parameters:**
- `strength`: 0.7-0.9 (how much to modify image)
- `num_inference_steps`: 50 (generation quality)
- `guidance_scale`: 9 (prompt adherence)

---

## 6. API Endpoints

### Backend API (FastAPI)

#### 1. POST `/analyze`
**Purpose:** Analyze uploaded image for facial features

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: `file` (image file)

**Response:**
```json
{
  "success": true,
  "face_detected": true,
  "landmarks": [...],  // 468 landmark points
  "hairline": {...},    // Hairline curve coordinates
  "face_shape": "oval",
  "face_proportions": {
    "width": 150,
    "height": 200,
    "forehead_height": 60
  },
  "image_quality": {
    "blur_score": 0.85,
    "is_blurry": false
  }
}
```

#### 2. POST `/simulate`
**Purpose:** Generate hair simulation on uploaded image

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body:
  - `file`: image file
  - `density`: 10-80 (hair density)
  - `hairline_adjustment`: -50 to 50
  - `hair_color`: hex color (e.g., #2C1810)
  - `hairstyle`: short/medium/long/buzz/fade/transplant/dense/receding

**Response:**
```json
{
  "success": true,
  "image_url": "data:image/png;base64,...",
  "parameters": {
    "density": 45,
    "hairline_adjustment": 0,
    "hair_color": "#2C1810",
    "hairstyle": "short"
  }
}
```

#### 3. POST `/grafts`
**Purpose:** Calculate hair graft requirements

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body:
  - `file`: image file
  - `density`: 10-80 (desired density)

**Response:**
```json
{
  "success": true,
  "grafts_needed": 2500,
  "norwood_scale": 3,
  "balding_area_cm2": 50,
  "grafts_per_cm2": 50,
  "estimated_cost": 7500,
  "breakdown": {
    "hairline": 800,
    "mid_scalp": 1000,
    "crown": 700
  }
}
```

---

## 7. Frontend Architecture

### Component Structure

#### Main Components

1. **App.tsx** - Root component
   - Manages global state (uploaded file, analysis results, simulation params)
   - Handles API calls to backend
   - Coordinates between sub-components

2. **SimulationControls.tsx**
   - Sliders for density (10-80)
   - Hairline adjustment (-50 to 50)
   - Hair color picker
   - Hairstyle selector
   - Debounced onChange for performance

3. **ImageUploader.tsx**
   - React Dropzone integration
   - Drag and drop file upload
   - Image preview
   - File validation

4. **ResultsDisplay.tsx**
   - Before/after image comparison
   - Analysis results display
   - Graft calculation results
   - Download functionality

### State Management

**Global State (App.tsx):**
```typescript
{
  uploadedFile: File | null,
  analysisResult: AnalysisResult | null,
  simulationResult: string | null,  // base64 image URL
  graftResult: GraftResult | null,
  params: {
    density: number,
    hairlineAdjustment: number,
    hairColor: string,
    hairstyle: string
  }
}
```

### API Integration

**services/api.ts:**
```typescript
// Analyze image
export async function analyzeImage(file: File): Promise<AnalysisResult>

// Simulate hair
export async function simulateHair(
  file: File,
  params: SimulationParams
): Promise<SimulationResult>

// Calculate grafts
export async function calculateGrafts(
  file: File,
  density: number
): Promise<GraftResult>
```

All API calls use Axios with base URL `http://localhost:8000`

---

## 8. Data Flow

### Complete User Flow

```
1. User uploads image
   ↓
2. Frontend sends POST /analyze
   ↓
3. Backend detects face landmarks (MediaPipe Face Mesh)
   ↓
4. Backend calculates face proportions and hairline
   ↓
5. Backend returns analysis data
   ↓
6. Frontend displays analysis results
   ↓
7. User adjusts parameters (density, color, hairstyle)
   ↓
8. Frontend sends POST /simulate
   ↓
9. Backend generates scalp mask (MediaPipe Selfie Segmentation)
   ↓
10. Backend draws hair strands procedurally
    ↓
11. Backend returns simulated image (base64)
    ↓
12. Frontend displays before/after comparison
    ↓
13. User can request graft calculation
    ↓
14. Frontend sends POST /grafts
    ↓
15. Backend calculates graft requirements
    ↓
16. Frontend displays graft estimate
```

### Image Processing Pipeline

```
Original Image
    ↓
Resize (if > 1024px)
    ↓
Convert BGR to RGB (for MediaPipe)
    ↓
Face Detection (MediaPipe Face Mesh)
    ↓
Landmark Extraction (468 points)
    ↓
Face Analysis (proportions, shape, hairline)
    ↓
Scalp Mask Generation (MediaPipe Selfie Segmentation)
    ↓
Mask Refinement (cutoff, curve, blur, threshold)
    ↓
Hair Strand Drawing (procedural)
    ↓
Color Gradient Application
    ↓
Highlight Strand Addition
    ↓
Output Image (base64 encoded)
```

---

## 9. Configuration and Environment

### Environment Variables (.env)

```env
REPLICATE_API_TOKEN=r8_**************************************
```

**REPLICATE_API_TOKEN:** Required for Stable Diffusion AI generation via Replicate API. Currently not actively used due to fallback to local generation.

### Backend Configuration

**app.py:**
- CORS enabled for all origins
- LRU cache for simulation results (max 50 entries)
- Max image size: 1024px (resized if larger)
- Supported formats: JPG, PNG, WEBP

### Frontend Configuration

**vite.config.ts:**
- Development server: localhost:5173
- Build output: dist/
- React plugin enabled

**tailwind.config.js:**
- Content paths: ./index.html, ./src/**/*.{js,ts,jsx,tsx}
- Theme: Custom color palette for UI

---

## 10. Conclusion

HairArchitect AI is a comprehensive web application that combines modern computer vision techniques with web technologies to provide virtual hair transplant simulation.

### Key Strengths

1. **Advanced Face Detection:** Uses MediaPipe Face Mesh for precise 468-point landmark detection
2. **Accurate Scalp Masking:** MediaPipe Selfie Segmentation provides accurate person/background separation
3. **Real-time Analysis:** Fast processing with efficient algorithms
4. **Modern Tech Stack:** React + TypeScript frontend, FastAPI backend
5. **Responsive UI:** TailwindCSS for beautiful, responsive design
6. **Multiple Hairstyles:** Support for 8 different hair styles
7. **Customizable:** Density, color, and hairline adjustment options

### Current Implementation

The system currently uses **procedural hair generation** - drawing individual hair strands as curved lines on the scalp area. This approach:
- Generates 4,000-10,000 strands per image
- Uses 1-pixel thickness for realistic appearance
- Includes color gradients and highlights
- Provides real-time generation without external API dependencies

### Future Enhancements

1. **AI Generation:** Re-enable Stable Diffusion via Replicate API for photorealistic hair
2. **3D Simulation:** Add 3D hair modeling for more realistic results
3. **Video Support:** Extend to video analysis and simulation
4. **Mobile App:** Develop native mobile applications
5. **Improved Accuracy:** Enhanced facial analysis with more ML models

### Technical Summary

- **Backend:** Python 3.x with FastAPI, MediaPipe, OpenCV
- **Frontend:** React 18 + TypeScript + Vite + TailwindCSS
- **Computer Vision:** MediaPipe Face Mesh (468 landmarks), Selfie Segmentation
- **Image Processing:** OpenCV for all image manipulations
- **API:** RESTful API with 3 main endpoints
- **Deployment:** Can be deployed as containerized application

The project demonstrates successful integration of computer vision, web development, and user experience design to create a practical tool for hair transplant visualization.
