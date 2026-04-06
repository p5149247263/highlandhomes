import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0e1d25",
        mist: "#eef4f5",
        accent: "#0f766e",
        coral: "#ef6f52",
        gold: "#f4b942"
      },
      boxShadow: {
        panel: "0 12px 28px rgba(15, 35, 45, 0.08)"
      }
    }
  },
  plugins: []
};

export default config;
