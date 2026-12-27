import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      // During local `npm run dev`, forward API calls to the Flask backend.
      "/api": "http://localhost:5000",
    },
  },
});
