'use client'

import React, { useCallback, useState } from 'react'

interface UploadZoneProps {
  onFileSelect: (file: File) => void
  status: 'idle' | 'uploading' | 'done' | 'error'
  disabled: boolean
}

export function UploadZone({ onFileSelect, status, disabled }: UploadZoneProps) {
  const [isDragOver, setIsDragOver] = useState(false)
  const [localError, setLocalError] = useState('')

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    if (!disabled) setIsDragOver(true)
  }, [disabled])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const validateAndSelect = (file: File) => {
    setLocalError('')
    if (!file.name.endsWith('.bib')) {
      setLocalError('Hanya file .bib yang didukung')
      return
    }
    if (file.size > 4 * 1024 * 1024) {
      setLocalError('Ukuran file maksimal 4MB')
      return
    }
    onFileSelect(file)
  }

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    if (disabled) return

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndSelect(e.dataTransfer.files[0])
    }
  }, [disabled, onFileSelect])

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndSelect(e.target.files[0])
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      document.getElementById('file-upload')?.click()
    }
  }

  return (
    <div className="upload-container">
      <div 
        className={`upload-zone ${isDragOver ? 'drag-over' : ''} ${status}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !disabled && document.getElementById('file-upload')?.click()}
        role="button"
        tabIndex={disabled ? -1 : 0}
        onKeyDown={handleKeyDown}
        aria-label="Upload file BibTeX"
        aria-disabled={disabled}
      >
        <input 
          id="file-upload"
          type="file" 
          accept=".bib" 
          onChange={handleChange} 
          disabled={disabled}
          style={{ display: 'none' }}
        />
        
        <div className="upload-content">
          {status === 'idle' || status === 'error' ? (
            <>
              <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className="upload-icon">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
              <h3 className="upload-title">Tarik & Letakkan file .bib di sini</h3>
              <p className="upload-subtitle">atau klik untuk mencari (Maks 4MB)</p>
            </>
          ) : status === 'uploading' ? (
            <div className="uploading-state">
              <span className="spinner"></span>
              <p>Menganalisis file...</p>
            </div>
          ) : status === 'done' ? (
            <>
              <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="success-icon">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                <polyline points="22 4 12 14.01 9 11.01" />
              </svg>
              <h3 className="upload-title">Analisis Selesai</h3>
            </>
          ) : null}
        </div>
      </div>
      {localError && <p className="error-message inline-error" role="alert">{localError}</p>}

      <style jsx>{`
        .upload-container {
          width: 100%;
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-2);
        }
        .upload-zone {
          width: 100%;
          border: 3px dashed var(--accent-main);
          border-radius: var(--radius-card);
          padding: var(--space-8);
          text-align: center;
          background: rgba(37, 99, 235, 0.04);
          cursor: pointer;
          transition: all var(--transition-normal);
          position: relative;
          overflow: hidden;
          box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.1);
        }
        .upload-zone:focus-visible {
          outline: 3px solid var(--accent-main);
          outline-offset: 4px;
        }
        .upload-zone.drag-over {
          border-color: var(--upload-border-active);
          background: var(--color-blue-50);
          transform: scale(1.02);
        }
        .upload-zone.uploading {
          cursor: default;
          border-style: solid;
        }
        .upload-zone.done {
          border-color: var(--success-main);
          background: var(--color-emerald-50);
          border-style: solid;
        }
        .upload-content {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-4);
          pointer-events: none;
        }
        .upload-icon {
          color: var(--text-secondary);
        }
        .success-icon {
          color: var(--success-main);
          animation: scaleIn var(--transition-normal);
        }
        .upload-title {
          font-family: var(--font-body);
          font-weight: 600;
          font-size: var(--text-xl);
          color: var(--text-primary);
        }
        .upload-subtitle {
          color: var(--text-secondary);
          font-size: var(--text-sm);
        }
        .spinner {
          width: 40px;
          height: 40px;
          border: 3px solid var(--color-slate-200);
          border-top-color: var(--accent-main);
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }
        .uploading-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-4);
        }
        .uploading-state p {
          color: var(--text-secondary);
          animation: pulse 1.5s infinite;
        }
        .inline-error {
          color: var(--color-coral-500);
          font-size: var(--text-sm);
        }
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
        @keyframes scaleIn {
          from { transform: scale(0.5); opacity: 0; }
          to { transform: scale(1); opacity: 1; }
        }
      `}</style>
    </div>
  )
}
