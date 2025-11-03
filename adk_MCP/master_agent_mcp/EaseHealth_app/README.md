# EaseHealth - HSA Management App

A modern Health Savings Account application built with React, TypeScript, Vite, and Tailwind CSS.

## Features

- 💰 **HSA Balance Management** - Track Health Savings Account balance
- 💳 **Transaction Management** - Add funds, pay expenses, and transfer to savings
- 📊 **Expense Analytics** - Visualize medical expenses by category
- 🏥 **Medical Categories** - Doctor visits, Pharmacy, Hospital, Insurance, etc.
- 📈 **Real-time Updates** - Instant balance and transaction updates

## Quick Start

### 1. Install Dependencies

```bash
npm install
```

### 2. Run Development Server

```bash
npm run dev
```

The app will open automatically at `http://localhost:3000`

### 3. Build for Production

```bash
npm run build
```

### 4. Preview Production Build

```bash
npm run preview
```

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Fast build tool
- **Tailwind CSS** - Utility-first styling
- **Lucide React** - Beautiful icons

## Project Structure

```
EaseHealth_app/
├── src/
│   ├── App.tsx          # Main application component
│   ├── main.tsx         # Application entry point
│   └── index.css        # Global styles with Tailwind
├── index.html           # HTML template
├── package.json         # Dependencies and scripts
├── tsconfig.json        # TypeScript configuration
├── vite.config.ts       # Vite configuration
└── tailwind.config.js   # Tailwind CSS configuration
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build

## Features Overview

### Overview Tab
- Add HSA contributions
- Pay medical expenses
- Transfer to health savings
- Category selection for transactions

### Transactions Tab
- View complete transaction history
- Color-coded by transaction type
- Icons for different medical categories

### Expense Analysis Tab
- Breakdown of medical expenses by category
- Visual progress bars
- Total expense summary

## Customization

### Adding New Medical Categories

Edit the `categories` array in `src/App.tsx`:

```typescript
const categories = [
  { value: 'new_category', label: 'New Category', icon: YourIcon },
  // ... existing categories
];
```

### Modifying Initial Balance

Change the initial state in `src/App.tsx`:

```typescript
const [balance, setBalance] = useState(5000); // Change this value
const [savingsBalance, setSavingsBalance] = useState(2000); // Change this value
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT

