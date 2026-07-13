/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // --- TwinOps AI "control room" palette ---
        slate: {
          950: "#0B1018", // deep background
          900: "#0E1420", // base background
          850: "#121A28",
          800: "#161D2B", // panel surface
          700: "#1E2738", // raised surface / hover
          600: "#2B3648", // borders
        },
        fog: "#8A94A6",   // muted text
        paper: "#EDEFF4", // high-contrast text
        amber: {
          DEFAULT: "#F2A73B", // signal amber — agents / attention
          soft: "#F2A73B1A",
        },
        cyan: {
          DEFAULT: "#4FD1C5", // twin cyan — simulation / data
          soft: "#4FD1C51A",
        },
        coral: {
          DEFAULT: "#E8604C", // risk coral — risk / alerts
          soft: "#E8604C1A",
        },
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'IBM Plex Sans'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
      boxShadow: {
        panel: "0 1px 0 0 rgba(255,255,255,0.03) inset, 0 8px 24px -12px rgba(0,0,0,0.6)",
      },
      keyframes: {
        pulseline: {
          "0%": { strokeDashoffset: "240" },
          "100%": { strokeDashoffset: "0" },
        },
        nodepulse: {
          "0%, 100%": { opacity: "0.55", transform: "scale(1)" },
          "50%": { opacity: "1", transform: "scale(1.15)" },
        },
      },
      animation: {
        pulseline: "pulseline 3.2s linear infinite",
        nodepulse: "nodepulse 2.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
