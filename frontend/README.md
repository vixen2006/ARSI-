# 🖥️ ARSI Frontend Dashboard

The user interface for the **AI Reliability & Solvability Index (ARSI)** platform. Built with **Vue 3**, **Vite**, **Pinia**, and **ApexCharts**, it features a modern, responsive, high-fidelity dark glassmorphic design system styled using vanilla CSS.

---

## 🚀 Key Features

* **Run Setup Form**: Easily select the target model provider (Anthropic, OpenAI, etc.), enter the exact model identifier, adjust weighting sliders for each dimension, and choose between Auto (AI Judge) and Manual scoring modes.
* **Interactive Radial Gauge**: Visualises the final ARSI Composite Score using an ApexCharts gauge with color-coded gradients mapping to evaluation grades.
* **Dimension Radar Chart**: Displays a multi-dimensional plot comparing the scores across all five dimensions.
* **Granular Dimension Cards**: Inspect individual score components, weight percentages, and whether any specific dimension triggered a critical **Veto Rule** block.
* **Question-by-Question Inspector**:
  * View target AI responses.
  * Check judge evaluations and rubrics (for Auto runs).
  * Update/submit manual scores (0–10) with text rationales (for Manual runs or overrides).
* **Evaluation History Log**: Browse and search all past evaluation runs with their grades, timestamps, and target model configurations.
* **Settings & Config**: Fine-tune global default weights and evaluate thresholds.

---

## 🛠️ Project Setup

### Prerequisites
* **Node.js 18+**
* **npm**

### Installation
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```

### Run Locally
To spin up the local hot-reloading development server:
```bash
npm run dev
```
The application will be accessible at: **`http://localhost:5173/`**

### Build for Production
To bundle the frontend resources for production deployment:
```bash
npm run build
```
This generates static files in the `/dist` directory. You can preview the production bundle using:
```bash
npm run preview
```

---

## 📂 Directory Structure

```
frontend/
├── public/                 # Static assets
├── src/
│   ├── api/
│   │   └── arsi.js         # Axios API connection endpoints
│   ├── components/
│   │   ├── ARSIGauge.vue   # Custom radial gauge chart wrapper
│   │   └── RadarChart.vue  # Custom spider/radar chart wrapper
│   ├── views/
│   │   ├── Configure.vue   # Global weighting management view
│   │   ├── Dashboard.vue   # Detailed run inspection view
│   │   ├── Evaluate.vue    # Run configuration and creation view
│   │   └── History.vue     # Runs list and historical browser view
│   ├── App.vue             # Root layout with sidebar navigation
│   ├── index.css           # Core dark glassmorphism styling
│   └── main.js             # App bootstrap (Vue, Router, Pinia)
├── index.html              # HTML shell template
├── package.json
└── vite.config.js
```

---

## 🎨 Design System & Custom Styling

* **Theme**: Premium dark mode featuring glassmorphism elements (`backdrop-filter: blur()`).
* **Visual Polish**: Consistent gradients, smooth transitions, high-contrast typography (Inter/Outfit), and clear safety indicators (red alerts for vetoed scores).
* **CSS System**: Designed strictly using modular vanilla CSS found in `src/index.css`.
