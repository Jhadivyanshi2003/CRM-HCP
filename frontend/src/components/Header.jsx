import React from 'react';
import { AppBar, Toolbar, Typography, Box, Chip, Avatar } from '@mui/material';
import CloudQueueIcon from '@mui/icons-material/CloudQueue';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import PsychologyIcon from '@mui/icons-material/Psychology';

const Header = () => {
  // Use VITE_GROQ_MODEL if provided, or default to standard model
  const activeModel = import.meta.env.VITE_GROQ_MODEL || 'gemma2-9b-it';

  return (
    <AppBar position="static" color="inherit" elevation={1} sx={{ borderBottom: '1px solid #E5E5E5', backgroundColor: '#FFFFFF' }}>
      <Toolbar sx={{ justifyContent: 'space-between', px: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <CloudQueueIcon color="primary" sx={{ fontSize: 32 }} />
          <Box>
            <Typography variant="h6" component="h1" sx={{ fontWeight: 700, color: '#0176D3', lineHeight: 1.2 }}>
              salesforce hcp crm
            </Typography>
            <Typography variant="caption" sx={{ color: '#514F4D', fontWeight: 500, letterSpacing: 0.5, textTransform: 'uppercase' }}>
              AI-First Interactions Portal
            </Typography>
          </Box>
        </Box>

        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          {/* LLM Status Indicator */}
          <Chip
            icon={<PsychologyIcon sx={{ color: '#0176D3 !important' }} />}
            label={`Model: ${activeModel}`}
            variant="outlined"
            size="small"
            sx={{ 
              borderColor: '#E5E5E5', 
              color: '#181818', 
              fontWeight: 500,
              backgroundColor: '#F3F3F2',
              display: { xs: 'none', sm: 'inline-flex' }
            }}
          />

          {/* Database Online Status */}
          <Chip
            icon={<CheckCircleIcon color="success" />}
            label="Database Online"
            variant="outlined"
            color="success"
            size="small"
            sx={{ fontWeight: 500, backgroundColor: '#EAF8F0' }}
          />

          {/* User Profile */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Box sx={{ textAlign: 'right', display: { xs: 'none', md: 'block' } }}>
              <Typography variant="body2" sx={{ fontWeight: 600, color: '#181818' }}>
                Divyanshi Jha
              </Typography>
              <Typography variant="caption" sx={{ color: '#514F4D' }}>
                Medical Representative
              </Typography>
            </Box>
            <Avatar 
              sx={{ 
                bgcolor: '#0176D3', 
                width: 36, 
                height: 36, 
                fontWeight: 600,
                fontSize: '0.9rem' 
              }}
            >
              DJ
            </Avatar>
          </Box>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Header;
