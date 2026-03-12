# Local AI Agent Platform - Frontend

Privacy-first, hybrid local-cloud AI agent platform built with Next.js 14+ and TypeScript.

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ or 20+
- npm or yarn or pnpm

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local

# Edit .env.local with your configuration
```

### Development

```bash
# Run development server
npm run dev

# Open http://localhost:3000
```

### Build for Production

```bash
# Build the application
npm run build

# Start production server
npm start
```

## 📁 Project Structure

```
src/
├── app/              # Next.js App Router pages
├── components/       # Reusable React components
├── hooks/           # Custom React hooks
├── lib/             # Utility functions and helpers
├── store/           # Zustand state management
├── styles/          # Global styles and CSS variables
└── types/           # TypeScript type definitions
```

## 🎨 Design System

- **UI Components**: shadcn/ui + Radix UI
- **Styling**: Tailwind CSS + CSS Variables
- **Icons**: Lucide Icons
- **Animations**: Framer Motion
- **Theme**: Centralized CSS variables in `styles/theme.css`

## 🔧 Key Features

- **Semantic HTML**: No `<div>` soup - uses proper HTML5 elements
- **Type Safety**: Full TypeScript with strict mode
- **Performance**: Optimized for low-end systems (8GB RAM minimum)
- **Offline Support**: IndexedDB for offline capabilities
- **Real-time Streaming**: Server-Sent Events for chat streaming
- **Responsive**: Mobile-first design

## 📚 Documentation

See [Project-Documentation.md](../Project-Documentation.md) for comprehensive documentation.
