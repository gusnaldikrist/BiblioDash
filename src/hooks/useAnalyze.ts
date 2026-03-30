import { useState } from 'react'
import { Status, PreviewData } from '../types'
import { parseXlsxPreview } from '../lib/parseXlsx'

export function useAnalyze() {
  const [fileName, setFileName] = useState<string>('')
  const [status, setStatus] = useState<Status>('idle')
  const [previewData, setPreviewData] = useState<PreviewData | null>(null)
  const [xlsxBlob, setXlsxBlob] = useState<Blob | null>(null)
  const [errorMessage, setErrorMessage] = useState<string>('')

  const analyze = async (selectedFile: File) => {
    setFileName(selectedFile.name)
    setStatus('uploading')
    setErrorMessage('')
    setPreviewData(null)
    setXlsxBlob(null)

    try {
      const formData = new FormData()
      formData.append('file', selectedFile)

      const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        let errorMsg = 'Gagal memproses file'
        try {
          const error = await response.json()
          errorMsg = error.error || error.message || errorMsg
        } catch {
          errorMsg = `Server error: ${response.status}`
        }
        throw new Error(errorMsg)
      }

      const blob = await response.blob()
      setXlsxBlob(blob)

      // Parse XLSX untuk preview tabel di browser
      const preview = await parseXlsxPreview(blob)
      setPreviewData(preview)
      setStatus('done')

    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Terjadi kesalahan tak terduga'
      setErrorMessage(message)
      setStatus('error')
    }
  }

  const reset = () => {
    setFileName('')
    setStatus('idle')
    setPreviewData(null)
    setXlsxBlob(null)
    setErrorMessage('')
  }

  return { fileName, status, previewData, xlsxBlob, errorMessage, analyze, reset }
}
