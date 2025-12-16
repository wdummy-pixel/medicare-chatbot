/**
 * File Upload Component
 */

import { useState, useRef } from "react";
import { Paperclip, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { APP_CONFIG } from "@/constants/config";
import { toast } from "sonner";

interface FileUploadProps {
  onFileSelect: (file: File | null) => void;
  disabled?: boolean;
}

export function FileUpload({ onFileSelect, disabled }: FileUploadProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];

    if (file) {
      // Validate file size
      const maxSize = APP_CONFIG.MAX_FILE_SIZE_MB * 1024 * 1024;
      if (file.size > maxSize) {
        toast.error(
          `File size must be less than ${APP_CONFIG.MAX_FILE_SIZE_MB}MB`
        );
        return;
      }

      // Validate file type
      const fileExtension = `.${file.name.split(".").pop()?.toLowerCase()}`;
      const allowedTypes = APP_CONFIG.ALLOWED_FILE_TYPES as readonly string[];

      if (!allowedTypes.includes(fileExtension)) {
        toast.error(
          "Invalid file type. Please upload PDF, TXT, JPG, or PNG files."
        );
        return;
      }

      setSelectedFile(file);
      onFileSelect(file);
    }
  };

  const handleRemoveFile = () => {
    setSelectedFile(null);
    onFileSelect(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleButtonClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="flex items-center gap-2">
      <input
        ref={fileInputRef}
        type="file"
        accept={APP_CONFIG.ALLOWED_FILE_TYPES.join(",")}
        onChange={handleFileChange}
        className="hidden"
        disabled={disabled}
      />

      {selectedFile ? (
        <div className="flex items-center gap-2 px-3 py-1.5 sm:px-4 sm:py-2 bg-[#1a8cff]/10 border border-[#1a8cff]/30 rounded-xl text-sm">
          <Paperclip className="h-4 w-4 text-[#1a8cff]" />
          <span className="text-[#1a8cff] max-w-[120px] sm:max-w-[150px] truncate font-medium">
            {selectedFile.name}
          </span>
          <button
            onClick={handleRemoveFile}
            className="text-[#1a8cff] hover:text-[#0d7ae6] transition-colors"
            disabled={disabled}
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      ) : (
        <Button
          type="button"
          variant="ghost"
          size="icon"
          onClick={handleButtonClick}
          disabled={disabled}
          className="h-[56px] w-[56px] sm:h-[60px] sm:w-[60px] rounded-xl hover:bg-[#1a8cff]/10 hover:text-[#1a8cff] transition-all"
        >
          <Paperclip className="h-5 w-5" />
        </Button>
      )}
    </div>
  );
}
