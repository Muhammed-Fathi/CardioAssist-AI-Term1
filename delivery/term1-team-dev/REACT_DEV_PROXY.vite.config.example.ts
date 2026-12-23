// Example Vite dev-server proxy for React clinician/admin teammates.
// Copy the `server` block into your own React app's `vite.config.ts`.
// Keeps browser traffic same-origin (`/v1/*`) — NO broad CORS changes needed on the backend.
//
// Set CAI_BACKEND_URL in your local shell to the loopback URL printed by `team_dev_runtime.py up`, e.g.:
//   Linux/macOS: CAI_BACKEND_URL=http://127.0.0.1:57731 npm run dev
//   PowerShell:  $env:CAI_BACKEND_URL="http://127.0.0.1:57731"; npm run dev

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const backendTarget = process.env.CAI_BACKEND_URL ?? "http://127.0.0.1:8011";

// Fail fast if accidentally pointed at a non-loopback host.
const parsed = new URL(backendTarget);
if (!["127.0.0.1", "localhost"].includes(parsed.hostname) || parsed.protocol !== "http:") {
  throw new Error(
    `CAI_BACKEND_URL must be an http://127.0.0.1:<port> local SAFE_SCOPE runtime (got ${backendTarget})`
  );
}

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/v1": {
        target: backendTarget,
        changeOrigin: false,
        secure: false,
      },
    },
  },
});
