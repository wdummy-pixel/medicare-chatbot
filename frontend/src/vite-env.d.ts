/// <reference types="vite/client" />
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_HOSPITAL_USER_ID: string;
  readonly VITE_WIDGET_POSITION: string;
  readonly VITE_PRIMARY_COLOR: string;
  readonly VITE_BOT_NAME: string;
  readonly VITE_DEBUG: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}