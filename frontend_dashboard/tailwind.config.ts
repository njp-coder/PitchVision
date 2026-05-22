import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        pitch: {
          green: '#2d5a1b',
          tan: '#c8a96e',
        },
      },
    },
  },
  plugins: [],
} satisfies Config
