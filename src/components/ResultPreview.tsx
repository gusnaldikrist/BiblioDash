'use client'

import React, { useState } from 'react'
import { PreviewData } from '../types'

interface ResultPreviewProps {
  data: PreviewData
}

// Label tab (English, user-friendly) → nama sheet API (Bahasa Indonesia dari generator.py)
const SHEET_MAP: Record<string, string> = {
  'Summary':                 'Summary Dataset',
  'Keywords':                'Kata Kunci',
  'Keyword Co-occurrence':   'Co-occurrence KW',
  'Authors':                 'Author',
  'Co-authorship':           'Co-authorship',
  'Journals':                'Jurnal',
  'Publications per Year':   'Publikasi per Tahun',
}

const TABS = Object.keys(SHEET_MAP)

// Deskripsi kolom (tooltip) berdasarkan nama kolom yang mungkin muncul
const COLUMN_DESCRIPTIONS: Record<string, string> = {
  // Keyword & Entities
  'Kata Kunci': 'Kata kunci (author keyword/index keyword) yang mewakili topik penelitian.',
  'Kata Kunci 1': 'Kata kunci pertama dalam pasangan (co-occurrence).',
  'Kata Kunci 2': 'Kata kunci kedua yang muncul bersamaan dengan Kata Kunci 1.',
  'Frekuensi': 'Jumlah dokumen di mana entitas ini (kata kunci/author/jurnal) muncul.',
  
  // Jaringan & Relasi (Network)
  'Link': 'Jumlah total koneksi unik (edges) yang dimiliki entitas ini dengan entitas lain.',
  'Total Link Strength': 'Total bobot semua koneksi yang dimiliki entitas ini dengan entitas lain. Menunjukkan seberapa sentral/terhubung entitas tersebut dalam seluruh jaringan.',
  
  // Penulis & Sumber
  'Nama Author': 'Nama peneliti atau penulis artikel.',
  'Author 1': 'Penulis pertama dalam relasi kolaborasi (co-authorship).',
  'Author 2': 'Penulis kedua yang menulis dokumen bersama Author 1.',
  'Nama Jurnal': 'Nama jurnal, prosiding, atau sumber tempat artikel diterbitkan.',
  
  // Identitas Dokumen & Waktu
  'Tahun (Median)': 'Nilai tengah tahun publikasi dari semua artikel yang memuat entitas ini.',
  'Tahun Pertama': 'Tahun paling awal di mana entitas ini muncul dalam dataset.',
  'Tahun Terakhir': 'Tahun paling akhir (terbaru) di mana entitas ini muncul dalam dataset.',
  'Tahun': 'Tahun artikel diterbitkan.',
  'Jumlah Publikasi': 'Total artikel yang diterbitkan pada tahun tersebut.',
  
  // Umum
  'No': 'Nomor urut data.',
  'Metrik': 'Kategori pengukuran statistik dari dataset (misal: total artikel, total penulis).',
  'Nilai': 'Jumlah kuantitatif dari metrik yang diukur.',
}

const TAB_DESCRIPTIONS: Record<string, string> = {
  'Summary': 'Ringkasan data bibliometrik: total artikel, penulis, dan kata kunci.',
  'Keywords': 'Daftar kata kunci yang paling sering muncul dan metrik jaringannya.',
  'Keyword Co-occurrence': 'Pasangan kata kunci yang sering muncul bersama dalam satu artikel.',
  'Authors': 'Daftar penulis beserta jumlah publikasi dan seberapa sering mereka berkolaborasi.',
  'Co-authorship': 'Jaringan kolaborasi antar penulis (siapa menulis bersama siapa).',
  'Journals': 'Daftar jurnal atau tempat publikasi artikel beserta frekuensinya.',
  'Publications per Year': 'Tren jumlah artikel yang diterbitkan dari tahun ke tahun.',
}

export function ResultPreview({ data }: ResultPreviewProps) {
  const [activeTab, setActiveTab] = useState(TABS[0])

  // Resolusi nama sheet yang tepat: pakai SHEET_MAP, fallback ke tab label itu sendiri
  // (robustness jika API berubah nama sheet)
  const sheetName = SHEET_MAP[activeTab] ?? activeTab
  const sheetData = data[sheetName] ?? []

  const getTooltipText = (key: string) => {
    return COLUMN_DESCRIPTIONS[key] || `Data untuk kolom ${key}`
  }

  return (
    <div className="preview-container">
      <div className="tab-list" role="tablist" aria-label="Sheet preview">
        {TABS.map(tab => {
          const isActive = activeTab === tab
          const tabId = `tab-${tab.replace(/\s+/g, '-').toLowerCase()}`
          const panelId = `panel-${tab.replace(/\s+/g, '-').toLowerCase()}`
          return (
            <button
              key={tab}
              id={tabId}
              role="tab"
              aria-selected={isActive}
              aria-controls={panelId}
              title={TAB_DESCRIPTIONS[tab] || `Buka tab ${tab}`}
              className={`tab-btn ${isActive ? 'active' : ''}`}
              onClick={() => setActiveTab(tab)}
            >
              {tab}
            </button>
          )
        })}
      </div>

      <div
        id={`panel-${activeTab.replace(/\s+/g, '-').toLowerCase()}`}
        className="tab-panel"
        role="tabpanel"
        aria-labelledby={`tab-${activeTab.replace(/\s+/g, '-').toLowerCase()}`}
      >
        {!sheetData || sheetData.length === 0 ? (
          <p className="empty-state">Tidak ada data untuk sheet ini.</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  {Object.keys(sheetData[0]).map((key) => (
                    <th key={key} scope="col" title={getTooltipText(key)}>
                      <span className="th-content">{key}</span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sheetData.map((row, i) => (
                  <tr key={i}>
                    {Object.entries(row).map(([col, val]) => (
                      <td key={col}>{String(val ?? '')}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <style jsx>{`
        .preview-container {
          background: var(--bg-surface);
          border: 1px solid var(--border-subtle);
          border-radius: var(--radius-card);
          overflow: hidden;
          animation: slideUp var(--transition-normal);
          width: 100%;
          box-shadow: var(--shadow-soft);
        }

        .tab-list {
          display: flex;
          overflow-x: auto;
          border-bottom: 1px solid var(--border-subtle);
          scrollbar-width: none;
        }

        .tab-list::-webkit-scrollbar {
          display: none;
        }

        .tab-btn {
          padding: var(--space-4) var(--space-6);
          color: var(--text-secondary);
          font-weight: 500;
          white-space: nowrap;
          border-bottom: 2px solid transparent;
          transition: all var(--transition-fast);
        }

        .tab-btn:hover {
          color: var(--text-primary);
          background: var(--color-slate-100);
        }

        .tab-btn.active {
          color: var(--accent-main);
          border-bottom-color: var(--accent-main);
          background: var(--tab-active-bg);
          font-weight: 600;
        }

        .tab-btn:focus-visible {
          outline: 2px solid var(--accent-main);
          outline-offset: -2px;
        }

        .tab-panel {
          padding: var(--space-4);
          max-height: 400px;
          overflow-y: auto;
        }

        .table-wrapper {
          width: 100%;
          overflow-x: auto;
        }

        table {
          width: 100%;
          border-collapse: collapse;
          font-size: var(--text-sm);
        }

        th {
          background: var(--table-header-bg);
          color: var(--text-primary);
          font-weight: 600;
          text-align: left;
          padding: var(--space-3) var(--space-4);
          position: sticky;
          top: 0;
          z-index: 10;
        }

        .th-content {
          position: relative;
          display: inline-flex;
          align-items: center;
          gap: var(--space-2);
          cursor: help;
          border-bottom: 1px dotted var(--text-secondary);
        }

        td {
          padding: var(--space-3) var(--space-4);
          border-bottom: 1px solid var(--border-subtle);
          color: var(--text-secondary);
          font-family: var(--font-mono);
        }

        tr:hover td {
          background: var(--table-row-hover);
          color: var(--text-primary);
        }

        .empty-state {
          color: var(--text-secondary);
          text-align: center;
          padding: var(--space-8);
        }

        @keyframes slideUp {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @media (max-width: 768px) {
          .tab-btn {
            padding: var(--space-3) var(--space-4);
            font-size: var(--text-sm);
          }
          td, th {
            padding: var(--space-2) var(--space-3);
          }
        }
      `}</style>
    </div>
  )
}
