import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Provider } from 'react-redux'
import { ThemeProvider, createTheme } from '@mui/material/styles'
import CssBaseline from '@mui/material/CssBaseline'
import store from './redux/store'
import './index.css'
import App from './App.jsx'

// Salesforce Lightning theme palette
const theme = createTheme({
  palette: {
    primary: {
      main: '#0176D3', // Salesforce CRM Blue
      light: '#1B96FF',
      dark: '#014B88',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#107C41', // CRM Green
      light: '#13A153',
      dark: '#0B522B',
      contrastText: '#ffffff',
    },
    background: {
      default: '#F3F3F2', // Light Salesforce-like background
      paper: '#ffffff',
    },
    text: {
      primary: '#181818',
      secondary: '#514F4D',
    },
  },
  typography: {
    fontFamily: '"Inter", Arial, sans-serif',
    h1: { fontSize: '2rem', fontWeight: 700 },
    h2: { fontSize: '1.5rem', fontWeight: 600 },
    h3: { fontSize: '1.25rem', fontWeight: 600 },
    body1: { fontSize: '0.875rem' },
    body2: { fontSize: '0.75rem' },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          borderRadius: 4,
          fontWeight: 600,
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          boxShadow: '0 2px 4px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.04)',
          border: '1px solid #E5E5E5',
        },
      },
    },
  },
});

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <Provider store={store}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <App />
      </ThemeProvider>
    </Provider>
  </StrictMode>,
)
