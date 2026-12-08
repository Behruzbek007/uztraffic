import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '../index.css'
import { Dashboard } from './Dashboard'
import { ThemeProvider } from './theme'
import { LangProvider } from '../i18n/Provider'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <LangProvider>
      <ThemeProvider>
        <Dashboard />
      </ThemeProvider>
    </LangProvider>
  </StrictMode>,
)
