import * as XLSX from 'xlsx'
import { PreviewData } from '../types'

export async function parseXlsxPreview(blob: Blob): Promise<PreviewData> {
  const arrayBuffer = await blob.arrayBuffer()
  const workbook = XLSX.read(arrayBuffer, { type: 'array' })
  
  const result: PreviewData = {}
  
  for (const sheetName of workbook.SheetNames) {
    const worksheet = workbook.Sheets[sheetName]
    // Get up to 50 rows for preview to save browser memory
    const json = XLSX.utils.sheet_to_json<Record<string, any>>(worksheet)
    result[sheetName] = json.slice(0, 50)
  }
  
  return result
}
