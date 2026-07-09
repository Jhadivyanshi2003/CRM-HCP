import React, { useState } from 'react';
import { Box, Container, Grid, Snackbar, Alert } from '@mui/material';
import Header from './components/Header';
import ChatPanel from './components/ChatPanel';
import HistoryTable from './components/HistoryTable';

function App() {
  const [alert, setAlert] = useState({
    open: false,
    message: '',
    severity: 'success' // 'success', 'error', 'info', 'warning'
  });

  const handleShowAlert = (message, severity = 'success') => {
    setAlert({
      open: true,
      message,
      severity
    });
  };

  const handleCloseAlert = (event, reason) => {
    if (reason === 'clickaway') {
      return;
    }
    setAlert({ ...alert, open: false });
  };

  return (
    <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', backgroundColor: '#F3F3F2' }}>
      {/* Header section */}
      <Header />

      {/* Main CRM Content Portal */}
      <Container maxWidth="xl" sx={{ mt: 3, mb: 4, flexGrow: 1 }}>
        <Grid container spacing={3}>
          {/* Conversational Einstein AI Assistant - Full Width Dashboard Panel */}
          <Grid item xs={12} sx={{ display: 'flex', flexDirection: 'column', height: '550px' }}>
            <ChatPanel onShowAlert={handleShowAlert} />
          </Grid>

          {/* Bottom panel: Timeline interaction tables logs history */}
          <Grid item xs={12}>
            <HistoryTable onShowAlert={handleShowAlert} />
          </Grid>
        </Grid>
      </Container>

      {/* Toast Notification Alert */}
      <Snackbar 
        open={alert.open} 
        autoHideDuration={4000} 
        onClose={handleCloseAlert}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert 
          onClose={handleCloseAlert} 
          severity={alert.severity} 
          variant="filled"
          sx={{ width: '100%', borderRadius: 2, fontWeight: 500 }}
        >
          {alert.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default App;
