import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' });

export const metadata: Metadata = {
  title: 'PlanMate AI — Konsultan Bisnis AI untuk UMKM',
  description:
    'Ubah ide bisnis jadi business plan lengkap dalam 5 menit. Multi-agent AI dengan analisis pasar, proyeksi keuangan, strategi marketing, dan analisis risiko.',
  keywords: ['business plan', 'UMKM', 'AI agent', 'konsultan bisnis', 'Indonesia'],
  authors: [{ name: 'Adhitya Naufal' }],
  openGraph: {
    title: 'PlanMate AI',
    description: 'Konsultan bisnis AI untuk UMKM Indonesia',
    type: 'website',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="id" className={inter.variable} suppressHydrationWarning>
      <body className="min-h-screen bg-background font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
