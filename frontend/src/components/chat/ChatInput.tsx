/**
 * Chat Input Component - With Auto-Focus
 */

import { useState, useRef, useEffect, KeyboardEvent } from "react";
import { Send, Paperclip, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { APP_CONFIG } from "@/constants/config";
import { toast } from "sonner";

interface ChatInputProps {
  onSendMessage: (text: string, file?: File) => void;
  disabled?: boolean;
}

export function ChatInput({ onSendMessage, disabled }: ChatInputProps) {
  const [inputValue, setInputValue] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-focus on mount and when disabled state changes
  useEffect(() => {
    if (!disabled && inputRef.current) {
      inputRef.current.focus();
    }
  }, [disabled]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const maxSize = APP_CONFIG.MAX_FILE_SIZE_MB * 1024 * 1024;
      if (file.size > maxSize) {
        toast.error(
          `File size must be less than ${APP_CONFIG.MAX_FILE_SIZE_MB}MB`
        );
        return;
      }

      const fileExtension = `.${file.name.split(".").pop()?.toLowerCase()}`;
      const allowedTypes = APP_CONFIG.ALLOWED_FILE_TYPES as readonly string[];
      if (!allowedTypes.includes(fileExtension)) {
        toast.error("Invalid file type");
        return;
      }

      setSelectedFile(file);
    }
  };

  const handleSend = () => {
    if ((!inputValue.trim() && !selectedFile) || disabled) return;

    onSendMessage(inputValue.trim(), selectedFile || undefined);
    setInputValue("");
    setSelectedFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";

    // Re-focus input after sending
    setTimeout(() => {
      inputRef.current?.focus();
    }, 100);
  };

  const handleKeyPress = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-border bg-background p-4">
      {/* Hidden File Input */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept={APP_CONFIG.ALLOWED_FILE_TYPES.join(",")}
        className="hidden"
      />

      {/* File Preview */}
      {selectedFile && (
        <div className="mb-3 flex items-center gap-2 rounded-lg bg-muted px-3 py-2">
          <Paperclip className="h-4 w-4 text-muted-foreground" />
          <span className="flex-1 text-sm truncate">{selectedFile.name}</span>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => {
              setSelectedFile(null);
              if (fileInputRef.current) fileInputRef.current.value = "";
            }}
            className="h-6 w-6 p-0 hover:bg-destructive/10 hover:text-destructive flex-shrink-0"
          >
            <X className="h-4 w-4" />
          </Button>
        </div>
      )}

      {/* Input Row */}
      <div className="flex items-center gap-2">
        <Button
          variant="ghost"
          size="icon"
          onClick={() => fileInputRef.current?.click()}
          disabled={disabled}
          className="h-10 w-10 shrink-0 text-muted-foreground hover:text-foreground rounded-full hover:bg-primary/10"
        >
          <Paperclip className="h-5 w-5" />
        </Button>

        <Input
          ref={inputRef}
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Type your message..."
          disabled={disabled}
          className="flex-1 h-10 px-4 rounded-full bg-muted/50 border-2 border-primary/20 focus:border-primary  transition-all"
        />

        <Button
          onClick={handleSend}
          disabled={disabled || (!inputValue.trim() && !selectedFile)}
          className="h-10 w-10 shrink-0 rounded-full bg-primary hover:bg-primary/90"
          size="icon"
        >
          <Send className="h-5 w-5" />
        </Button>
      </div>

      {/* Disclaimer */}
      <p className="text-xs text-muted-foreground mt-2 text-center">
        AI can make mistakes. Check important info.
      </p>
    </div>
  );
}
