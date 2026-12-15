/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        surface: '#FAFAF9',
        ink: '#1C1917',
        brand: {
          50: '#FFF7ED',
          100: '#FFEDD5',
          200: '#FED7AA',
          500: '#F97316',
          600: '#EA580C',
          700: '#C2410C',
        },
      },
      boxShadow: {
        card: '0 1px 3px rgba(28, 25, 23, 0.04), 0 4px 14px rgba(28, 25, 23, 0.03)',
        elevated: '0 16px 36px -10px rgba(28, 25, 23, 0.14)',
      },
    },
  },
  plugins: [],
};
