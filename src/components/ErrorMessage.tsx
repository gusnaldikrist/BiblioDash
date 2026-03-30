'use client'

import React from 'react'

interface ErrorMessageProps {
  message: string
  onRetry: () => void
}

export function ErrorMessage({ message, onRetry }: ErrorMessageProps) {
  return (
    <div className="error-container" role="alert" aria-live="polite">
      <div className="error-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="8" x2="12" y2="12" />
          <line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
      </div>
      <div className="error-content">
        <h4 className="error-title">Gagal Menganalisis File</h4>
        <p className="error-desc">{message}</p>
      </div>
      <button className="retry-btn" onClick={onRetry}>
        Coba Lagi
      </button>

      <style jsx>{`
        .error-container {
          display: flex;
          align-items: center;
          gap: var(--space-4);
          background: rgba(244, 63, 94, 0.1);
          border: 1px solid var(--color-coral-500);
          border-radius: var(--radius-card);
          padding: var(--space-4);
          width: 100%;
          animation: slideIn var(--transition-normal);
        }

        .error-icon {
          color: var(--color-coral-500);
          flex-shrink: 0;
        }

        .error-content {
          flex-grow: 1;
        }

        .error-title {
          font-family: var(--font-body);
          color: var(--color-coral-500);
          font-weight: 600;
          margin-bottom: var(--space-1);
        }

        .error-desc {
          color: var(--text-secondary);
          font-size: var(--text-sm);
        }

        .retry-btn {
          color: var(--color-coral-500);
          background: rgba(244, 63, 94, 0.1);
          padding: var(--space-2) var(--space-4);
          border-radius: var(--radius-button);
          font-weight: 600;
          font-size: var(--text-sm);
          transition: all var(--transition-fast);
          white-space: nowrap;
        }

        .retry-btn:hover {
          background: rgba(244, 63, 94, 0.2);
        }

        .retry-btn:focus-visible {
          outline: 2px solid var(--color-coral-500);
          outline-offset: 2px;
        }

        @keyframes slideIn {
          from { opacity: 0; transform: translateY(-10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @media (max-width: 600px) {
          .error-container {
            flex-direction: column;
            text-align: center;
          }
          .retry-btn {
            width: 100%;
          }
        }
      `}</style>
    </div>
  )
}
