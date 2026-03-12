/**
 * Root Layout Component
 * 
 * The main layout wrapper for the entire application.
 * Configures fonts, metadata, and global providers.
 */

import type { Metadata } from 'next';
import { Inter, JetBrains_Mono } from 'next/font/google';
import { Toaster } from '@/components/ui/toaster';
import '@/app/globals.css';
import { ClientProviders } from './providers';

/**
 * Inter font configuration (sans-serif)
 * Used for body text and general UI
 */
const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

/**
 * JetBrains Mono font configuration (monospace)
 * Used for code blocks and technical content
 */
const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-jetbrains-mono',
  display: 'swap',
});

/**
 * Application metadata
 */
export const metadata: Metadata = {
  title: {
    default: 'Local AI Agent Platform',
    template: '%s | Local AI Agent Platform',
  },
  description:
    'Create, manage, and deploy AI agents locally with hybrid cloud execution. Secure, private, and optimized for low-end systems.',
  keywords: [
    'AI',
    'artificial intelligence',
    'local AI',
    'AI agents',
    'machine learning',
    'llama',
    'chatbot',
    'privacy',
    'self-hosted',
  ],
  authors: [{ name: 'Your Name' }],
  creator: 'Your Name',
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://yourdomain.com',
    title: 'Local AI Agent Platform',
    description:
      'Create, manage, and deploy AI agents locally with hybrid cloud execution.',
    siteName: 'Local AI Agent Platform',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Local AI Agent Platform',
    description:
      'Create, manage, and deploy AI agents locally with hybrid cloud execution.',
    creator: '@yourusername',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  icons: {
    icon: '/favicon.ico',
    shortcut: '/favicon-16x16.png',
    apple: '/apple-touch-icon.png',
  },
  manifest: '/site.webmanifest',
};

/**
 * Root layout component
 * 
 * Wraps all pages with consistent layout, fonts, and providers.
 * 
 * @param children - Page content to render
 */
export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body
        className={`${inter.variable} ${jetbrainsMono.variable} font-sans antialiased`}
      >
        <ClientProviders>
          {children}
          <Toaster />
        </ClientProviders>
      </body>
    </html>
  );
}
