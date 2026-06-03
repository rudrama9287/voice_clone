/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        studio: {
          bg:      "#0a0a0f",
          surface: "#111118",
          card:    "#16161f",
          border:  "#1e1e2e",
          accent:  "#6c63ff",
          accent2: "#a78bfa",
          text:    "#e2e2f0",
          muted:   "#6b6b8a",
        }
      },
      fontFamily: {
        sans: ["'Inter'", "system-ui", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      }
    }
  },
  plugins: []
}
