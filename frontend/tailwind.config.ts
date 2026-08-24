import type { Config } from "tailwindcss";

// Color tokens carried over from the psx-ai-analyzer.html prototype
// (MASTER PROMPT #44) -- dark institutional-terminal palette.
const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0a0c10",
        "bg-1": "#0d1015",
        panel: "#12151b",
        "panel-2": "#171b23",
        "panel-3": "#1c212b",
        border: "#232834",
        "border-soft": "#1a1e27",
        text: "#e9edf3",
        "text-dim": "#9aa3b2",
        "text-faint": "#5c6473",
        green: "#34d999",
        "green-dim": "#1c6b4e",
        red: "#ff5f6d",
        "red-dim": "#7a2530",
        amber: "#ffb454",
        cyan: "#49d3e8",
        purple: "#9c8dff",
        gold: "#d9b86a",
      },
      fontFamily: {
        display: ["'Space Grotesk'", "system-ui", "sans-serif"],
        body: ["Inter", "system-ui", "sans-serif"],
        mono: ["'IBM Plex Mono'", "ui-monospace", "monospace"],
      },
      borderRadius: {
        DEFAULT: "10px",
        lg: "16px",
      },
    },
  },
  plugins: [],
};

export default config;
