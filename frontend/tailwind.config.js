/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Vedic Modernism Design System
        primary: '#681300',
        'primary-container': '#8c250a',
        'on-primary': '#ffffff',
        'on-primary-container': '#ffa38c',

        secondary: '#7e5700',
        'secondary-container': '#feb300',
        'on-secondary': '#ffffff',
        'on-secondary-container': '#6a4800',

        tertiary: '#003d0c',
        'tertiary-container': '#005714',
        'on-tertiary': '#ffffff',

        surface: '#fff9ef',
        'surface-dim': '#dfd9d1',
        'surface-bright': '#fff9ef',
        'surface-container-lowest': '#ffffff',
        'surface-container-low': '#f9f3ea',
        'surface-container': '#f3ede4',
        'surface-container-high': '#ede7df',
        'surface-container-highest': '#e7e2d9',
        'surface-variant': '#e7e2d9',

        'on-surface': '#1d1b16',
        'on-surface-variant': '#58423c',

        outline: '#8b716b',
        'outline-variant': '#dfc0b8',

        error: '#ba1a1a',
        'error-container': '#ffdad6',
        'on-error': '#ffffff',

        'inverse-surface': '#32302a',
        'inverse-on-surface': '#f6f0e7',
        'inverse-primary': '#ffb4a2',

        // Legacy colors for backwards compatibility
        gold: {
          400: '#fbbf24',
          500: '#feb300',
          600: '#d97706'
        }
      },
      fontFamily: {
        headline: ['Noto Serif', 'Georgia', 'serif'],
        body: ['Manrope', 'system-ui', 'sans-serif'],
        label: ['Inter', 'system-ui', 'sans-serif'],
        sans: ['Manrope', 'system-ui', 'sans-serif'],
        serif: ['Noto Serif', 'Georgia', 'serif']
      },
      borderRadius: {
        'DEFAULT': '0.25rem',
        'sm': '0.125rem',
        'md': '0.375rem',
        'lg': '0.5rem',
        'xl': '0.75rem',
        '2xl': '1rem',
        '3xl': '1.5rem'
      },
      boxShadow: {
        'ambient': '0 32px 64px rgba(29, 27, 22, 0.06)',
        'lifted': '0 8px 32px rgba(29, 27, 22, 0.08)',
        'card': '0 4px 16px rgba(29, 27, 22, 0.04)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'spin-slow': 'spin 20s linear infinite',
        'trust-fill': 'trust-fill 0.5s ease-out forwards'
      }
    }
  },
  plugins: []
}
