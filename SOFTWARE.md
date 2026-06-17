# Software and Technologies Used in HairArchitect AI

## Backend Software

### Core Framework
- **Python** - Primary programming language (v3.x)
- **FastAPI** (v0.115.0) - Modern, fast web framework for building APIs
- **Uvicorn** (v0.32.0) - ASGI server for running FastAPI applications

### Computer Vision & AI Libraries
- **OpenCV** (v4.10.0.84) - Computer vision library for image processing
- **MediaPipe** (v0.10.18) - Google's ML framework for face detection and segmentation
  - Face Mesh - 468 facial landmark detection
  - Selfie Segmentation - Person/background separation
- **NumPy** (v1.26.4) - Numerical computing library for array operations
- **Pillow** (v10.4.0) - Python Imaging Library for image manipulation
- **scikit-image** (v0.24.0) - Image processing algorithms

### API & Networking
- **Replicate** (v0.34.1) - Python client for Replicate API (Stable Diffusion integration)
- **Requests** (v2.32.3) - HTTP library for API calls
- **python-multipart** (v0.0.17) - Multipart form data handling

### Configuration
- **python-dotenv** (v1.0.1) - Environment variable management from .env files

---

## Frontend Software

### Core Framework
- **React** (v18.2.0) - UI library for building user interfaces
- **TypeScript** (v5.2.2) - Type-safe JavaScript superset
- **Vite** (v5.0.8) - Fast build tool and development server

### UI Components & Styling
- **TailwindCSS** (v3.4.0) - Utility-first CSS framework
- **Framer Motion** (v10.16.16) - Animation library for React
- **Lucide React** (v0.294.0) - Icon library
- **Sonner** (v1.2.4) - Toast notification library
- **React Dropzone** (v14.2.3) - File upload component

### Data Visualization
- **Recharts** (v2.10.3) - Chart library for data visualization

### Utilities
- **Axios** (v1.6.2) - HTTP client for API requests
- **clsx** (v2.0.0) - Utility for constructing className strings
- **tailwind-merge** (v2.2.0) - Utility for merging Tailwind classes

### Build Tools
- **PostCSS** (v8.4.32) - CSS transformation tool
- **Autoprefixer** (v10.4.16) - CSS vendor prefixing
- **@vitejs/plugin-react** (v4.2.1) - Vite plugin for React

---

## Development Tools

### Backend
- **pip** - Python package manager
- **venv** - Python virtual environment

### Frontend
- **npm** - Node package manager
- **Node.js** - JavaScript runtime

---

## External Services

- **Replicate API** - Cloud API for Stable Diffusion AI image generation
- **MediaPipe** - Google's ML framework (runs locally, no API needed)

---

## Summary

**Total Backend Dependencies:** 11 Python packages  
**Total Frontend Dependencies:** 16 npm packages  
**External APIs:** 1 (Replicate - optional)  
**Local ML Frameworks:** 1 (MediaPipe)

The project uses a modern tech stack with Python/FastAPI for the backend and React/TypeScript for the frontend, with MediaPipe providing the core computer vision capabilities.
