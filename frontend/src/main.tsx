import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { ReportImport } from './features/report-import/ReportImport'
import './styles.css'

createRoot(document.getElementById('root')!).render(<StrictMode><ReportImport /></StrictMode>)
