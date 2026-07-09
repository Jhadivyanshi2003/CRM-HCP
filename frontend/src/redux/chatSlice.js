import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { chatApi } from '../services/api';

export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async (message, { getState, rejectWithValue }) => {
    try {
      const history = getState().chat.messages;
      const response = await chatApi.sendMessage(message, history);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message);
    }
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        sender: 'assistant',
        text: "Hello! I am your AI-First CRM Assistant. I can help you log, edit, search, summarize doctor interactions, schedule follow-ups, retrieve history, or recommend the Next Best Action. Try typing: 'Met Dr. Jessica Vance today, discussed Insulin-X launching. She was positive and requested clinical study reprint.' or 'Search interactions for Dr. Vance.'"
      }
    ],
    loading: false,
    error: null,
    lastToolCalled: null,
    lastToolOutput: null,
  },
  reducers: {
    clearChat: (state) => {
      state.messages = [
        {
          sender: 'assistant',
          text: "Hello! I am your AI-First CRM Assistant. How can I help you today?"
        }
      ];
      state.lastToolCalled = null;
      state.lastToolOutput = null;
    },
    clearToolOutput: (state) => {
      state.lastToolCalled = null;
      state.lastToolOutput = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        // Append user message immediately to the UI
        state.messages.push({
          sender: 'user',
          text: action.meta.arg
        });
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        const { response, tool_called, tool_output } = action.payload;
        state.messages.push({
          sender: 'assistant',
          text: response
        });
        state.lastToolCalled = tool_called;
        state.lastToolOutput = tool_output;
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.messages.push({
          sender: 'assistant',
          text: `System Alert: Failed to get agent response. Reason: ${action.payload}`
        });
      });
  }
});

export const { clearChat, clearToolOutput } = chatSlice.actions;
export default chatSlice.reducer;
