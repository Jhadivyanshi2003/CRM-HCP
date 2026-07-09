import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { 
  Box, Card, CardContent, Typography, TextField, Button, 
  CircularProgress, Chip, Avatar, Paper, Divider, IconButton 
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import DeleteSweepIcon from '@mui/icons-material/DeleteSweep';
import ConstructionIcon from '@mui/icons-material/Construction';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';
import { sendChatMessage, clearChat, clearToolOutput } from '../redux/chatSlice';
import { fetchInteractions } from '../redux/interactionSlice';

const SUGGESTIONS = [
  "Search interactions for Dr. Vance",
  "Summarize meetings with Dr. Jessica Vance",
  "What is the Next Best Action for Dr. Devendra Patel?",
  "Log meeting with Dr. Alan Chen today. Discussed Axonil efficacy. Sentiment positive. Outcome: scheduled video call."
];

const ChatPanel = ({ onShowAlert }) => {
  const dispatch = useDispatch();
  const messages = useSelector((state) => state.chat.messages);
  const loading = useSelector((state) => state.chat.loading);
  const lastTool = useSelector((state) => state.chat.lastToolCalled);
  const lastToolOutput = useSelector((state) => state.chat.lastToolOutput);

  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  // Monitor if a tool successfully updated data, and trigger table refresh
  useEffect(() => {
    if (lastTool && (lastTool === 'log_interaction_tool' || lastTool === 'edit_interaction_tool')) {
      onShowAlert(`AI Action: Execution of "${lastTool}" completed successfully!`, 'success');
      dispatch(fetchInteractions()); // Reload table
      dispatch(clearToolOutput()); // Clear so we don't trigger repeatedly
    }
  }, [lastTool, lastToolOutput, dispatch]);

  const handleSend = (textToSend) => {
    const text = textToSend || input;
    if (!text.trim()) return;
    
    setInput('');
    dispatch(sendChatMessage(text));
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClear = () => {
    dispatch(clearChat());
    onShowAlert('Conversational memory reset.', 'info');
  };

  return (
    <Card variant="outlined" sx={{ height: '100%', borderColor: '#E5E5E5', display: 'flex', flexDirection: 'column' }}>
      {/* Header bar */}
      <Box 
        sx={{ 
          borderBottom: '1px solid #E5E5E5', 
          px: 2, 
          py: 1.5, 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'center',
          backgroundColor: '#ffffff'
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <SmartToyIcon color="primary" />
          <Typography variant="h6" sx={{ fontSize: '1.1rem', fontWeight: 700, color: '#181818' }}>
            Einstein AI Assistant
          </Typography>
        </Box>
        <IconButton size="small" onClick={handleClear} title="Clear Chat History" color="error">
          <DeleteSweepIcon />
        </IconButton>
      </Box>

      {/* Messages area */}
      <Box 
        sx={{ 
          flexGrow: 1, 
          p: 2, 
          overflowY: 'auto', 
          backgroundColor: '#FAFAFA',
          display: 'flex',
          flexDirection: 'column',
          gap: 1.5
        }}
      >
        {messages.map((msg, index) => {
          const isUser = msg.sender === 'user';
          return (
            <Box 
              key={index} 
              sx={{ 
                display: 'flex', 
                alignItems: 'flex-start', 
                gap: 1,
                alignSelf: isUser ? 'flex-end' : 'flex-start',
                maxWidth: '85%'
              }}
            >
              {!isUser && (
                <Avatar sx={{ bgcolor: '#0176D3', width: 28, height: 28 }}>
                  <SmartToyIcon sx={{ fontSize: '1.1rem' }} />
                </Avatar>
              )}
              
              <Paper 
                elevation={0}
                sx={{ 
                  p: 1.5, 
                  borderRadius: 2, 
                  backgroundColor: isUser ? '#0176D3' : '#FFFFFF',
                  color: isUser ? '#FFFFFF' : '#181818',
                  border: isUser ? 'none' : '1px solid #E5E5E5',
                  boxShadow: '0 1px 2px rgba(0,0,0,0.05)',
                  whiteSpace: 'pre-wrap'
                }}
              >
                <Typography variant="body1" sx={{ fontSize: '0.85rem', lineHeight: 1.4 }}>
                  {msg.text}
                </Typography>
              </Paper>
              
              {isUser && (
                <Avatar sx={{ bgcolor: '#005FB2', width: 28, height: 28 }}>
                  <PersonIcon sx={{ fontSize: '1.1rem' }} />
                </Avatar>
              )}
            </Box>
          );
        })}

        {loading && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, alignSelf: 'flex-start' }}>
            <Avatar sx={{ bgcolor: '#0176D3', width: 28, height: 28 }}>
              <SmartToyIcon sx={{ fontSize: '1.1rem' }} />
            </Avatar>
            <Paper 
              elevation={0}
              sx={{ 
                p: 1.5, 
                borderRadius: 2, 
                backgroundColor: '#FFFFFF',
                border: '1px solid #E5E5E5',
                display: 'flex',
                alignItems: 'center',
                gap: 1.5
              }}
            >
              <CircularProgress size={16} />
              <Typography variant="caption" sx={{ color: '#514F4D', fontWeight: 500 }}>
                Einstein is analyzing intent and running graph tools...
              </Typography>
            </Paper>
          </Box>
        )}
        <div ref={messagesEndRef} />
      </Box>

      {/* Suggested prompts */}
      <Box sx={{ p: 1.5, borderTop: '1px solid #E5E5E5', backgroundColor: '#FFFFFF' }}>
        <Typography variant="caption" sx={{ display: 'block', mb: 1, color: '#514F4D', fontWeight: 600 }}>
          Suggested AI Actions:
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.75 }}>
          {SUGGESTIONS.map((sug, idx) => (
            <Chip
              key={idx}
              label={sug.length > 40 ? sug.slice(0, 40) + "..." : sug}
              variant="outlined"
              size="small"
              onClick={() => handleSend(sug)}
              disabled={loading}
              sx={{ fontSize: '0.75rem', cursor: 'pointer', borderColor: '#D9D9D9', '&:hover': { backgroundColor: '#F3F3F2' } }}
            />
          ))}
        </Box>
      </Box>

      {/* Chat text input area */}
      <Box sx={{ p: 1.5, borderTop: '1px solid #E5E5E5', backgroundColor: '#FFFFFF', display: 'flex', gap: 1 }}>
        <TextField
          fullWidth
          size="small"
          placeholder="Speak or type natural language to Eisenstein agent..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyPress}
          disabled={loading}
          sx={{ '& .MuiOutlinedInput-root': { borderRadius: 2 } }}
        />
        <Button 
          variant="contained" 
          color="primary" 
          onClick={() => handleSend()}
          disabled={loading || !input.trim()}
          sx={{ minWidth: 46, px: 1, borderRadius: 2 }}
        >
          <SendIcon />
        </Button>
      </Box>
    </Card>
  );
};

export default ChatPanel;
