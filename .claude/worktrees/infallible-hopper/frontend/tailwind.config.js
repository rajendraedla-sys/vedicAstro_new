/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        cosmic: {
          50: '#f0f0ff',
          100: '#e4e4ff',
          200: '#cdcbff',
          300: '#a9a4ff',
          400: '#8176ff',
          500: '#5f4dff',
          600: '#4e2ef7',
          700: '#411fe3',
          800: '#3619be',
          900: '#2e169a',
          950: '#1a0b66'
        },
        gold: {
          400: '#fbbf24',
          500: '#f59e0b',
          600: '#d97706'
        },
        deep: {
          900: '#0a0a14',
          800: '#0f0f1a',
          700: '#141428',
          600: '#1a1a38'
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif']
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'trust-fill': 'trust-fill 0.5s ease-out forwards'
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(95,77,255,0.3)' },
          '100%': { boxShadow: '0 0 20px rgba(95,77,255,0.8), 0 0 40px rgba(95,77,255,0.4)' }
        }
      }
    }
  },
  plugins: []
}
