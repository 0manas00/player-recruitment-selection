/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        // IBM Carbon-inspired palette
        carbon: {
          bg:      "#ffffff",
          surface: "#f4f4f4",
          border:  "#e0e0e0",
          text:    "#161616",
          muted:   "#525252",
          blue:    "#0f62fe",
          "blue-hover": "#0353e9",
          green:   "#198038",
          red:     "#da1e28",
          yellow:  "#f1c21b",
          purple:  "#6929c4",
        },
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
      },
    },
  },
  plugins: [],
};
