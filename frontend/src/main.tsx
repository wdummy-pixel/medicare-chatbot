/**
 * Main Entry Point
 */

import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { Toaster } from "sonner";
import { ThemeProvider } from "./components/ThemeProvider";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <ThemeProvider>
        <App />
      </ThemeProvider>
      <Toaster position="top-right" richColors />
    </ErrorBoundary>
  </React.StrictMode>
);
