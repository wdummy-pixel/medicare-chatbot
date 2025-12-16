/**
 * Theme Provider - Sets CSS Variables from Config
 */
import { useEffect } from "react";
import { useWidgetConfig } from "@/hooks/useWidgetConfig";

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const { config } = useWidgetConfig();

  useEffect(() => {
    if (config.primaryColor) {
      // Convert hex to HSL
      const hex = config.primaryColor.replace("#", "");
      const r = parseInt(hex.substring(0, 2), 16) / 255;
      const g = parseInt(hex.substring(2, 4), 16) / 255;
      const b = parseInt(hex.substring(4, 6), 16) / 255;

      const max = Math.max(r, g, b);
      const min = Math.min(r, g, b);
      let h = 0,
        s = 0,
        l = (max + min) / 2;

      if (max !== min) {
        const d = max - min;
        s = l > 0.5 ? d / (2 - max - min) : d / (max + min);

        switch (max) {
          case r:
            h = ((g - b) / d + (g < b ? 6 : 0)) / 6;
            break;
          case g:
            h = ((b - r) / d + 2) / 6;
            break;
          case b:
            h = ((r - g) / d + 4) / 6;
            break;
        }
      }

      // Convert to CSS HSL format
      const hsl = `${Math.round(h * 360)} ${Math.round(s * 100)}% ${Math.round(
        l * 100
      )}%`;

      // Set CSS variable
      document.documentElement.style.setProperty("--primary", hsl);

      // Optional: Set foreground color (white or black based on luminance)
      const foreground = l > 0.5 ? "0 0% 0%" : "0 0% 100%";
      document.documentElement.style.setProperty(
        "--primary-foreground",
        foreground
      );
    }
  }, [config.primaryColor]);

  return <>{children}</>;
}
