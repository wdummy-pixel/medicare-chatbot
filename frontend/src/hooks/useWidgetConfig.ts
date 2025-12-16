import { useState, useEffect } from 'react';
import { APP_CONFIG } from '@/constants/config';

export interface WidgetConfig {
  chatbotName: string;
  welcomeMessage: string;
  primaryColor: string;
  botIcon?: string | null;
  hospitalUserId: number;
}

export function useWidgetConfig() {
  const [config, setConfig] = useState<WidgetConfig>({
    ...APP_CONFIG.DEFAULT_CONFIG,
    hospitalUserId: APP_CONFIG.HOSPITAL_USER_ID
  } as WidgetConfig);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        // ✅ FIX: Add /api prefix to match backend route
        const response = await fetch(
          `${APP_CONFIG.API_BASE_URL}/api/widget/config/${APP_CONFIG.HOSPITAL_USER_ID}`
        );
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        setConfig(data);
        // console.log('✅ Loaded widget config:', data);
      } catch (error) {
        console.error('❌ Error fetching widget config:', error);
        setError('Failed to load configuration');
        // Use default config on error
        setConfig({
          ...APP_CONFIG.DEFAULT_CONFIG,
          hospitalUserId: APP_CONFIG.HOSPITAL_USER_ID
        } as WidgetConfig);
      } finally {
        setLoading(false);
      }
    };

    fetchConfig();
  }, []);

  return { config, loading, error };
}
