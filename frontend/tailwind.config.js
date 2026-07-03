/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bp: {
          bg: '#0F2A43',
          panel: '#15385A',
          panel2: '#1C4569',
          line: '#3E6E90',
          paper: '#F7F9FB',
          paperdim: '#E7EDF1',
          ink: '#10202E',
          text: '#E7EEF3',
          muted: '#8FAFC4',
          accent: '#FF6B35',
          accentDim: '#C9501F',
          success: '#2ECC71',
          warn: '#F4C430',
          danger: '#EF4444',
        },
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['"Inter"', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      backgroundImage: {
        'blueprint-grid':
          'linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px)',
      },
      backgroundSize: {
        grid: '28px 28px',
      },
    },
  },
  plugins: [],
}
