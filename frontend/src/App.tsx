/**
 * Main App Component
 */

import { ChatWidget } from "@/components/chat/ChatWidget";
import { useAuth } from "@/hooks/useAuth";
import "./App.css";

function App() {
  const { loading } = useAuth();
  if (loading) {
    return (
      <div className="fixed bottom-4 right-4 z-50">
        <div className="h-14 w-14 rounded-full bg-primary animate-pulse" />
      </div>
    );
  }

  return (
    <div className="app-container">
      {/* Chat Widget */}
      <ChatWidget />
    </div>
  );
}

export default App;
