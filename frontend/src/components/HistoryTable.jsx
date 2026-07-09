import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { 
  Box, Card, CardContent, Typography, TextField, MenuItem, 
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, 
  Paper, IconButton, Button, Chip, Tooltip, CircularProgress,
  Dialog, DialogTitle, DialogContent, DialogActions, Divider
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import DeleteIcon from '@mui/icons-material/Delete';
import SummarizeIcon from '@mui/icons-material/Summarize';
import EventRepeatIcon from '@mui/icons-material/EventRepeat';
import LightbulbIcon from '@mui/icons-material/Lightbulb';
import Skeleton from '@mui/material/Skeleton';
import { fetchInteractions, setFilters, clearFilters, removeInteraction } from '../redux/interactionSlice';
import { analyticsApi, chatApi } from '../services/api';
import { sendChatMessage } from '../redux/chatSlice';

const INTERACTION_TYPES = ['All Types', 'In-Person', 'Video Call', 'Email', 'Phone'];

const HistoryTable = ({ onShowAlert }) => {
  const dispatch = useDispatch();
  const list = useSelector((state) => state.interactions.list);
  const loading = useSelector((state) => state.interactions.loading);
  const filters = useSelector((state) => state.interactions.filters);

  // AI Modal States
  const [modalOpen, setModalOpen] = useState(false);
  const [modalTitle, setModalTitle] = useState('');
  const [modalContent, setModalContent] = useState('');
  const [modalLoading, setModalLoading] = useState(false);

  // Search input states
  const [searchTerm, setSearchTerm] = useState(filters.keyword);
  const [selectedType, setSelectedType] = useState('All Types');

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  // Apply search/filters
  const handleSearch = () => {
    const activeType = selectedType === 'All Types' ? '' : selectedType;
    dispatch(setFilters({ keyword: searchTerm, interaction_type: activeType }));
    dispatch(fetchInteractions({ keyword: searchTerm, interaction_type: activeType }));
  };

  const handleClearSearch = () => {
    setSearchTerm('');
    setSelectedType('All Types');
    dispatch(clearFilters());
    dispatch(fetchInteractions());
  };



  const handleDelete = (id) => {
    if (window.confirm("Are you sure you want to delete this interaction?")) {
      dispatch(removeInteraction(id))
        .unwrap()
        .then(() => {
          onShowAlert('Interaction deleted successfully.', 'success');
          dispatch(fetchInteractions());
        })
        .catch((err) => {
          onShowAlert(`Error deleting: ${err}`, 'error');
        });
    }
  };

  // Open modal and load AI summary
  const handleAISummarize = (hcpName) => {
    setModalOpen(true);
    setModalTitle(`Einstein Timeline Summary: ${hcpName}`);
    setModalLoading(true);
    setModalContent('');
    
    analyticsApi.getSummary(hcpName)
      .then((res) => {
        setModalContent(res.data.content);
      })
      .catch((err) => {
        setModalContent(`Failed to generate summary: ${err.message}`);
      })
      .finally(() => {
        setModalLoading(false);
      });
  };

  // Open modal and load follow up advice
  const handleAIFollowup = (hcpName) => {
    setModalOpen(true);
    setModalTitle(`Einstein Follow-up Planner: ${hcpName}`);
    setModalLoading(true);
    setModalContent('');

    analyticsApi.getFollowup(hcpName)
      .then((res) => {
        setModalContent(res.data.content);
      })
      .catch((err) => {
        setModalContent(`Failed to schedule followups: ${err.message}`);
      })
      .finally(() => {
        setModalLoading(false);
      });
  };

  // Open modal and load Next Best Action via chat endpoint direct query
  const handleAINextBestAction = (hcpName) => {
    setModalOpen(true);
    setModalTitle(`Einstein Next Best Action: ${hcpName}`);
    setModalLoading(true);
    setModalContent('');

    // Trigger next best action recommendation
    const promptMessage = `What is the Next Best Action for ${hcpName}?`;
    
    // We send message directly through api
    chatApi.sendMessage(promptMessage, [])
      .then((res) => {
        setModalContent(res.data.response);
      })
      .catch((err) => {
        setModalContent(`Failed to get Next Best Action advice: ${err.message}`);
      })
      .finally(() => {
        setModalLoading(false);
      });
  };

  const getTypeChipColor = (type) => {
    switch (type) {
      case 'In-Person': return { bg: '#E0F2FE', text: '#0369A1' }; // Blue
      case 'Video Call': return { bg: '#DCFCE7', text: '#15803D' }; // Green
      case 'Email': return { bg: '#FEF3C7', text: '#B45309' }; // Orange
      case 'Phone': return { bg: '#F3F4F6', text: '#4B5563' }; // Gray
      default: return { bg: '#E5E7EB', text: '#374151' };
    }
  };

  const getSentimentChipColor = (sentiment) => {
    switch (sentiment) {
      case 'Positive': return { bg: '#DEF7EC', text: '#03543F' }; // Green
      case 'Neutral': return { bg: '#FEF08A', text: '#713F12' }; // Yellow
      case 'Negative': return { bg: '#FDE8E8', text: '#9B1C1C' }; // Red
      default: return { bg: '#E5E7EB', text: '#374151' };
    }
  };

  return (
    <Card variant="outlined" sx={{ width: '100%', borderColor: '#E5E5E5', mt: 3 }}>
      <Box 
        sx={{ 
          borderBottom: '1px solid #E5E5E5', 
          px: 3, 
          py: 2, 
          display: 'flex', 
          flexDirection: { xs: 'column', sm: 'row' },
          justifyContent: 'space-between', 
          alignItems: 'center',
          gap: 2
        }}
      >
        <Typography variant="h6" sx={{ fontSize: '1.1rem', fontWeight: 700, color: '#181818' }}>
          Interaction History Log
        </Typography>

        {/* Filters */}
        <Box sx={{ display: 'flex', gap: 1, width: { xs: '100%', sm: 'auto' } }}>
          <TextField
            size="small"
            placeholder="Search doctor, topic, outcomes..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            InputProps={{
              startAdornment: <SearchIcon sx={{ color: '#888', mr: 1, fontSize: 20 }} />,
            }}
            sx={{ width: 220 }}
          />

          <TextField
            select
            size="small"
            value={selectedType}
            onChange={(e) => setSelectedType(e.target.value)}
            sx={{ width: 130 }}
          >
            {INTERACTION_TYPES.map((type) => (
              <MenuItem key={type} value={type}>
                {type}
              </MenuItem>
            ))}
          </TextField>

          <Button variant="contained" onClick={handleSearch} sx={{ minWidth: 80 }}>
            Filter
          </Button>
          <Button variant="outlined" color="inherit" onClick={handleClearSearch} sx={{ minWidth: 80 }}>
            Clear
          </Button>
        </Box>
      </Box>

      <CardContent sx={{ p: 0 }}>
        <TableContainer>
          <Table sx={{ minWidth: 900 }}>
            <TableHead sx={{ backgroundColor: '#F8F9FA' }}>
              <TableRow>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>HCP Name</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Date & Time</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Type</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Topics Discussed</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Sentiment</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Materials/Samples</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Outcomes</TableCell>
                <TableCell sx={{ fontWeight: 600, color: '#514F4D' }}>Follow-up Actions</TableCell>
                <TableCell align="center" sx={{ fontWeight: 600, color: '#514F4D' }}>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {loading ? (
                // Skeleton loading rows
                [1, 2, 3].map((idx) => (
                  <TableRow key={idx}>
                    <TableCell><Skeleton width={120} /></TableCell>
                    <TableCell><Skeleton width={80} /></TableCell>
                    <TableCell><Skeleton width={70} /></TableCell>
                    <TableCell><Skeleton width={160} /></TableCell>
                    <TableCell><Skeleton width={60} /></TableCell>
                    <TableCell><Skeleton width={110} /></TableCell>
                    <TableCell><Skeleton width={150} /></TableCell>
                    <TableCell><Skeleton width={120} /></TableCell>
                    <TableCell align="center"><Skeleton width={100} /></TableCell>
                  </TableRow>
                ))
              ) : list.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={9} align="center" sx={{ py: 6, color: '#514F4D' }}>
                    No interaction records found. Adjust filters or log a new meeting.
                  </TableCell>
                </TableRow>
              ) : (
                list.map((row) => {
                  const typeColor = getTypeChipColor(row.interaction_type);
                  const sentimentColor = getSentimentChipColor(row.observed_hcp_sentiment);
                  return (
                    <TableRow key={row.id} sx={{ '&:hover': { backgroundColor: '#FAF9F8' } }}>
                      {/* Name */}
                      <TableCell sx={{ fontWeight: 600 }}>{row.hcp_name}</TableCell>
                      
                      {/* Date & Time */}
                      <TableCell>
                        <Typography variant="body2" sx={{ fontWeight: 500 }}>{row.meeting_date}</Typography>
                        <Typography variant="caption" color="textSecondary">{row.meeting_time.slice(0, 5)}</Typography>
                      </TableCell>
                      
                      {/* Type */}
                      <TableCell>
                        <Chip 
                          label={row.interaction_type} 
                          size="small" 
                          sx={{ backgroundColor: typeColor.bg, color: typeColor.text, fontWeight: 600, borderRadius: 1 }} 
                        />
                      </TableCell>
                      
                      {/* Topics */}
                      <TableCell sx={{ maxWidth: 220 }}>
                        <Typography variant="body2" noWrap title={row.topics_discussed}>
                          {row.topics_discussed}
                        </Typography>
                      </TableCell>
                      
                      {/* Sentiment */}
                      <TableCell>
                        <Chip 
                          label={row.observed_hcp_sentiment} 
                          size="small" 
                          sx={{ backgroundColor: sentimentColor.bg, color: sentimentColor.text, fontWeight: 600, borderRadius: 1 }} 
                        />
                      </TableCell>
                      
                      {/* Materials/Samples */}
                      <TableCell sx={{ maxWidth: 180 }}>
                        {row.materials_shared && (
                          <Box sx={{ mb: 0.5 }}><Chip label={`Shared: ${row.materials_shared}`} size="small" variant="outlined" sx={{ fontSize: '0.7rem' }} /></Box>
                        )}
                        {row.samples_distributed && (
                          <Box><Chip label={`Dist: ${row.samples_distributed}`} size="small" variant="outlined" color="primary" sx={{ fontSize: '0.7rem' }} /></Box>
                        )}
                        {!row.materials_shared && !row.samples_distributed && '-'}
                      </TableCell>
                      
                      {/* Outcomes */}
                      <TableCell sx={{ maxWidth: 200 }}>
                        <Typography variant="body2" noWrap title={row.outcomes}>
                          {row.outcomes}
                        </Typography>
                      </TableCell>
                      
                      {/* Follow-up */}
                      <TableCell sx={{ maxWidth: 180 }}>
                        <Typography variant="body2" noWrap title={row.follow_up_actions || ''}>
                          {row.follow_up_actions || '-'}
                        </Typography>
                      </TableCell>
                      
                      {/* Actions */}
                      <TableCell align="center">
                        <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>

                          <Tooltip title="Delete Record">
                            <IconButton size="small" onClick={() => handleDelete(row.id)} color="error">
                              <DeleteIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>

                          <Divider orientation="vertical" flexItem sx={{ mx: 0.5 }} />

                          {/* AI Action triggers */}
                          <Tooltip title="AI Summarize Meetings">
                            <IconButton size="small" color="secondary" onClick={() => handleAISummarize(row.hcp_name)}>
                              <SummarizeIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          
                          <Tooltip title="AI Plan Follow-ups">
                            <IconButton size="small" color="secondary" onClick={() => handleAIFollowup(row.hcp_name)}>
                              <EventRepeatIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          
                          <Tooltip title="AI Next Best Action">
                            <IconButton size="small" sx={{ color: '#D97706' }} onClick={() => handleAINextBestAction(row.hcp_name)}>
                              <LightbulbIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        </Box>
                      </TableCell>
                    </TableRow>
                  );
                })
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </CardContent>

      {/* AI Modals */}
      <Dialog 
        open={modalOpen} 
        onClose={() => setModalOpen(false)} 
        maxWidth="md" 
        fullWidth
        PaperProps={{ sx: { borderRadius: 3 } }}
      >
        <DialogTitle sx={{ fontWeight: 700, borderBottom: '1px solid #E5E5E5', py: 2 }}>
          {modalTitle}
        </DialogTitle>
        <DialogContent sx={{ py: 3, backgroundColor: '#FAFAFA' }}>
          {modalLoading ? (
            <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 6, gap: 2 }}>
              <CircularProgress size={40} />
              <Typography variant="body2" color="textSecondary">
                Einstein Agent is compiling historical records and generating insights...
              </Typography>
            </Box>
          ) : (
            <Paper 
              elevation={0} 
              sx={{ 
                p: 3, 
                borderRadius: 2, 
                border: '1px solid #E5E5E5', 
                whiteSpace: 'pre-wrap', 
                fontSize: '0.9rem', 
                lineHeight: 1.6,
                backgroundColor: '#ffffff'
              }}
            >
              {modalContent}
            </Paper>
          )}
        </DialogContent>
        <DialogActions sx={{ borderTop: '1px solid #E5E5E5', px: 3, py: 1.5 }}>
          <Button onClick={() => setModalOpen(false)} variant="contained">
            Close Panel
          </Button>
        </DialogActions>
      </Dialog>
    </Card>
  );
};

export default HistoryTable;
