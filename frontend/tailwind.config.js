/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef4ff",
          100: "#dde9ff",
          200: "#b8d0ff",
          300: "#84adff",
          400: "#4d83ff",
          500: "#2259ff",
          600: "#143fe6",
          700: "#0e31b4",
          800: "#0c278c",
          900: "#0a1f6b",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
