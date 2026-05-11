/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: "#0f2a44",
        ink: "#172033",
        muted: "#667085",
      },
      boxShadow: {
        soft: "0 10px 30px rgba(15, 42, 68, 0.08)",
      },
    },
  },
  plugins: [],
};

