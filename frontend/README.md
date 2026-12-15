# CampusBite — React + Vite + Tailwind Template

Complete React conversion of the **CampusBite Canteen Ordering & Counter Operations** web application.

## Features Included
- **Unified Authentication (`UnifiedAuthView.jsx`)**: Student self-registration & login, database owner login (`owner@canteen.edu` / `admin`), and 1-click demo access.
- **Student Self-Order Portal (`StudentPortal.jsx`)**: 62-item photo menu, category & Veg/Non-Veg filters, live search, slide-over food tray drawer, payment mode selector, live order status banner, and scannable QR pickup pass (`qrcode.react`) with PNG download.
- **Counter Operations Dashboard (`OwnerDashboard.jsx`)**: Real-time 3-column order workflow (`Preparing` → `Ready at Counter` → `Collected Today`), QR/Token handover verification, live stock (`In Stock` / `Sold Out`) toggles, inline price editing, and daily special creator.
- **Sales Ledger & ML Demand Forecasting (`AnalyticsPanel.jsx`)**: Trailing 7-day interactive SVG bar chart, historical date lookup with meal-slot & payment-mode splits, and 14-day ML demand forecasting with kitchen prep quantity recommendations.

## Quick Start

```bash
npm install
npm run dev
```

Copy `.env.example` to `.env` if the backend is not running at
`http://localhost:8000/api/v1`. The frontend uses `VITE_API_BASE_URL` for
authentication and backend API requests.
