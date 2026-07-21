import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./features/**/*.{ts,tsx}"],
  theme: { extend: { colors: { primary: "hsl(var(--primary))", surface: "hsl(var(--surface))", canvas: "hsl(var(--canvas))", ink: "hsl(var(--ink))", muted: "hsl(var(--muted))", line: "hsl(var(--line))", danger: "hsl(var(--danger))", success: "hsl(var(--success))" }, boxShadow: { card: "0 1px 3px rgba(31, 41, 55, .08)" }, borderRadius: { card: "1rem" } } },
  plugins: [],
};
export default config;
