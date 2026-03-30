import type { Metadata } from 'next'
import { Fraunces, DM_Sans, Fira_Code } from 'next/font/google'
import './globals.css'

const fraunces = Fraunces({ 
  subsets: ['latin'],
  variable: '--font-display',
  display: 'swap',
})

const dmSans = DM_Sans({ 
  subsets: ['latin'],
  variable: '--font-body',
  display: 'swap',
})

const firaCode = Fira_Code({ 
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'BiblioSheet',
  description: 'Sistem Analisis Bibliometrik: Konversi .bib ke .xlsx',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="id" className={`${fraunces.variable} ${dmSans.variable} ${firaCode.variable}`}>
      <body>{children}</body>
    </html>
  )
}
