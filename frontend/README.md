# Frontend - Multi-Agent AI-Assisted Coding Platform

React/Next.js frontend application for the Multi-Agent AI-Assisted Text & Image Coding Platform.

## Getting Started

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API URL
```

3. Run development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                    # Next.js app directory
│   ├── auth/              # Authentication pages
│   ├── dashboard/         # Dashboard page
│   ├── projects/          # Project pages
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Home page
├── components/            # React components
│   ├── layout/           # Layout components
│   ├── projects/         # Project components
│   ├── coding/          # Coding interface components
│   └── evaluation/      # Evaluation components
├── lib/                  # Utilities
│   └── api.ts           # API client
├── store/               # State management (Zustand)
└── types/               # TypeScript types
```

## Features Implemented

- ✅ Authentication (Login/Register)
- ✅ Dashboard with project list
- ✅ Basic project management UI
- ✅ API integration setup

## Features To Be Implemented

- [ ] Project creation/editing
- [ ] Data upload interface
- [ ] Coding scheme editor
- [ ] AI agent configuration
- [ ] Pipeline designer
- [ ] Text coding interface
- [ ] Image coding interface
- [ ] Hybrid validation mode
- [ ] Evaluation dashboard
- [ ] Chatbot assistant

## Tech Stack

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Query** - Data fetching and caching
- **Zustand** - State management
- **React Hook Form** - Form handling
- **Axios** - HTTP client

