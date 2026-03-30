'use client'

import React from 'react'

interface DownloadButtonProps {
  blob: Blob | null
  disabled: boolean
  /** Nama file asli dari user, dipakai sebagai dasar nama file download */
  sourceFileName?: string
}

export function DownloadButton({ blob, disabled, sourceFileName }: DownloadButtonProps) {
  const handleDownload = () => {
    if (!blob || disabled) return

    // Buat nama file berdasarkan nama file asli dari user
    const base = sourceFileName
      ? sourceFileName.replace(/\.bib$/i, '')
      : 'bibliodash_result'
    const downloadName = `${base}_analysis.xlsx`

    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = downloadName
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  return (
    <>
      <button
        className="download-btn"
        onClick={handleDownload}
        disabled={disabled}
        aria-label="Download hasil analisis sebagai file Excel"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="7 10 12 15 17 10" />
          <line x1="12" y1="15" x2="12" y2="3" />
        </svg>
        Download .xlsx
      </button>

      <style jsx>{`
        .download-btn {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: var(--space-2);
          background: var(--accent-main);
          color: #FFFFFF;
          font-weight: 600;
          font-size: var(--text-base);
          padding: var(--space-3) var(--space-8);
          border-radius: var(--radius-button);
          width: 100%;
          max-width: 300px;
          margin: 0 auto;
          transition: all var(--transition-normal);
        }

        .download-btn:hover:not(:disabled) {
          background: var(--accent-hover);
          transform: translateY(-2px);
          box-shadow: var(--shadow-soft);
        }

        .download-btn:active:not(:disabled) {
          transform: translateY(0);
        }

        .download-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
          filter: grayscale(100%);
        }

        .download-btn:focus-visible {
          outline: 2px solid var(--accent-main);
          outline-offset: 4px;
        }
      `}</style>
    </>
  )
}
