'use client'

import React from 'react'
import { UploadZone } from '@/components/UploadZone'
import { ResultPreview } from '@/components/ResultPreview'
import { DownloadButton } from '@/components/DownloadButton'
import { ErrorMessage } from '@/components/ErrorMessage'
import { useAnalyze } from '@/hooks/useAnalyze'

export default function Home() {
  const { fileName, status, previewData, xlsxBlob, errorMessage, analyze, reset } = useAnalyze()

  return (
    <main className="container">
      <header className="header">
        <h1 className="title">BiblioSheet</h1>
        <p className="subtitle">
          Sistem Analisis Bibliometrik. Mengubah file metadata .bib Anda menjadi format Excel (.xlsx) yang rapi secara instan.
        </p>
      </header>

      {status !== 'done' && (
        <section className="instructions">
          <div className="instructions-grid">
            <div className="instruction-card">
              <h3>1. Dapatkan File (.bib)</h3>
              <div className="instruction-subcard">
                <h4>Mendeley</h4>
                <ol>
                  <li>Pilih referensi yang ingin diekspor.</li>
                  <li>Klik kanan &gt; <strong>Export...</strong></li>
                  <li>Pilih format: <strong>BibTeX (*.bib)</strong>.</li>
                </ol>
              </div>
              <div className="instruction-subcard">
                <h4>Publish or Perish</h4>
                <ol>
                  <li>Lakukan penelusuran literatur.</li>
                  <li>Centang hasil yang relevan.</li>
                  <li>Klik <strong>Save Results</strong> &gt; <strong>BibTeX</strong>.</li>
                </ol>
              </div>
            </div>
            <div className="instruction-card">
              <h3>2. Cleaning Metadata (Sebelum Ekspor)</h3>
              <p className="instruction-desc">Sangat disarankan untuk mengelola dan membersihkan metadata menggunakan <strong className="highlight">Mendeley</strong> sebelum diekspor ke format `.bib`.</p>
              <ul>
                <li><strong>Lengkapi Data Kosong:</strong> Pastikan judul, penulis, nama jurnal, tahun, dan DOI sudah terisi lengkap di panel Mendeley.</li>
                <li><strong>Hapus Redundansi:</strong> Gunakan fitur <em>Check for Duplicates</em> pada Mendeley untuk menghapus artikel yang sama atau duplikat.</li>
                <li><strong>Cek Konsistensi:</strong> Pastikan penulisan judul dan metadata menggunakan format yang rapi (tidak berantakan atau tertukar).</li>
              </ul>
              <p className="instruction-desc" style={{ marginTop: 'var(--space-2)'}}>
                <em>Semakin bersih metadata di Mendeley/PoP, semakin rapi hasil Excel yang Anda dapatkan.</em>
              </p>
            </div>
          </div>
        </section>
      )}

      <section className="upload-section">
        {status === 'error' && (
           <div className="error-wrapper">
             <ErrorMessage message={errorMessage} onRetry={reset} />
           </div>
        )}
        
        <UploadZone 
          onFileSelect={analyze} 
          status={status} 
          disabled={status === 'uploading'} 
        />
      </section>

      {status === 'done' && previewData && (
        <section className="results-section">
          <div className="section-header">
            <h2>Preview Hasil Analisis</h2>
            <p>Menampilkan 50 baris pertama untuk setiap sheet.</p>
          </div>
          
          <ResultPreview data={previewData} />
          
          <div className="download-wrapper">
            <DownloadButton blob={xlsxBlob} disabled={!xlsxBlob} sourceFileName={fileName} />
            
            <div className="reset-wrapper">
              <button
                className="reset-btn"
                onClick={reset}
                aria-label="Upload file .bib baru"
              >
                ↺ Analisis File Lain
              </button>
            </div>
          </div>
        </section>
      )}

      <footer className="footer">
        <p>BiblioSheet &copy; {new Date().getFullYear()}</p>
      </footer>

      <style jsx>{`
        .container {
          max-width: 1024px;
          margin: 0 auto;
          padding: var(--space-8) var(--space-4);
          display: flex;
          flex-direction: column;
          gap: var(--space-12);
        }

        .header {
          text-align: center;
          animation: fadeIn var(--transition-normal) forwards;
        }

        .title {
          font-size: var(--text-4xl);
          color: var(--text-primary);
          margin-bottom: var(--space-2);
          letter-spacing: -0.02em;
        }

        .subtitle {
          color: var(--text-secondary);
          font-size: var(--text-lg);
          max-width: 600px;
          margin: 0 auto;
        }

        .instructions {
          text-align: left;
          background: var(--bg-surface);
          border: 1px solid var(--border-subtle);
          border-radius: var(--radius-card);
          padding: var(--space-6);
          box-shadow: var(--shadow-soft);
          animation: fadeIn var(--transition-normal) forwards;
          animation-delay: 50ms;
          opacity: 0;
        }

        .instructions h3 {
          font-family: var(--font-body);
          font-size: var(--text-xl);
          margin-bottom: var(--space-4);
          color: var(--text-primary);
          border-bottom: 2px solid var(--border-subtle);
          padding-bottom: var(--space-2);
        }

        .instructions-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: var(--space-8);
        }

        .instruction-card {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .instruction-subcard h4 {
          font-size: var(--text-base);
          color: var(--accent-main);
          margin-bottom: var(--space-2);
        }
        .instruction-desc {
          color: var(--text-secondary);
          font-size: var(--text-sm);
          margin-bottom: var(--space-2);
          line-height: 1.5;
        }

        .instruction-card ul {
          padding-left: var(--space-4);
          color: var(--text-secondary);
          font-size: var(--text-sm);
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
          list-style-type: disc;
        }

        .instruction-subcard ol {
          padding-left: var(--space-4);
          color: var(--text-secondary);
          font-size: var(--text-sm);
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
          list-style-type: decimal;
        }

        .instructions strong, .highlight {
          color: var(--text-primary);
        }

        .upload-section {
          animation: fadeIn var(--transition-normal) forwards;
          animation-delay: 150ms;
          opacity: 0;
        }

        .error-wrapper {
          margin-bottom: var(--space-4);
        }

        .results-section {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .section-header h2 {
          font-size: var(--text-2xl);
          margin-bottom: var(--space-1);
        }

        .section-header p {
          color: var(--text-secondary);
        }

        .download-wrapper {
          margin-top: var(--space-8);
          margin-bottom: var(--space-4);
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-4);
        }

        .reset-wrapper {
          margin-top: var(--space-2);
        }

        .reset-btn {
          color: var(--text-secondary);
          font-size: var(--text-sm);
          padding: var(--space-2) var(--space-4);
          border-radius: var(--radius-button);
          transition: color var(--transition-fast), background var(--transition-fast);
        }

        .reset-btn:hover {
          color: var(--text-primary);
          background: var(--color-slate-100);
        }

        .reset-btn:focus-visible {
          outline: 2px solid var(--accent-main);
          outline-offset: 2px;
        }

        .footer {
          margin-top: auto;
          text-align: center;
          padding-top: var(--space-8);
          border-top: 1px solid var(--border-subtle);
          color: var(--text-secondary);
          font-size: var(--text-sm);
        }

        .footer a {
          color: var(--accent-main);
          text-decoration: underline;
          text-decoration-color: transparent;
          transition: text-decoration-color var(--transition-fast);
        }

        .footer a:hover {
          text-decoration-color: var(--accent-main);
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @media (max-width: 768px) {
          .container {
            padding: var(--space-6) var(--space-4);
            gap: var(--space-8);
          }
          .title {
            font-size: var(--text-3xl);
          }
          .subtitle {
            font-size: var(--text-base);
          }
          .instructions-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </main>
  )
}
