// Data types untuk PreviewData dari API
export interface PreviewData {
  [sheetName: string]: Record<string, any>[]
}

export type Status = 'idle' | 'uploading' | 'done' | 'error'

// Fix TypeScript support for <style jsx> (styled-jsx in Next.js)
declare module 'react' {
  interface StyleHTMLAttributes<T> extends React.HTMLAttributes<T> {
    jsx?: boolean
    global?: boolean
  }
}
