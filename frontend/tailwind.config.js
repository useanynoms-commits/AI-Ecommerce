/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './app/**/*.{js,jsx}', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#fafaf9', 100: '#f4f4f2', 200: '#e8e8e6',
          300: '#d8d8d5', 400: '#a5a6a8', 500: '#777b82',
          600: '#414348', 700: '#303135', 800: '#232427', 900: '#17181b'
        },
        accent: {
          400: '#a5a6a8', 500: '#414348', 600: '#232427'
        }
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', 'SF Pro Display', 'Segoe UI', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 10px 34px rgba(24, 24, 27, 0.055)',
        glow: '0 0 0 4px rgba(24, 24, 27, 0.06)',
      },
      animation: {
        'fade-in': 'fadeIn 0.3s ease-out',
        'slide-up': 'slideUp 0.4s ease-out',
        'pulse-slow': 'pulse 3s ease-in-out infinite',
      },
      keyframes: {
        fadeIn: { '0%': { opacity: 0 }, '100%': { opacity: 1 } },
        slideUp: { '0%': { opacity: 0, transform: 'translateY(12px)' }, '100%': { opacity: 1, transform: 'translateY(0)' } },
      },
    }
  },
  plugins: []
}
