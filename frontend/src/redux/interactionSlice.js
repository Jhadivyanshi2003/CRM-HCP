import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { interactionApi } from '../services/api';

export const fetchInteractions = createAsyncThunk(
  'interactions/fetchAll',
  async (filters, { rejectWithValue }) => {
    try {
      const response = await interactionApi.getAll(filters);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message);
    }
  }
);

export const addInteraction = createAsyncThunk(
  'interactions/add',
  async (data, { rejectWithValue }) => {
    try {
      const response = await interactionApi.create(data);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message);
    }
  }
);

export const updateInteraction = createAsyncThunk(
  'interactions/update',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const response = await interactionApi.update(id, data);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message);
    }
  }
);

export const removeInteraction = createAsyncThunk(
  'interactions/remove',
  async (id, { rejectWithValue }) => {
    try {
      await interactionApi.delete(id);
      return id;
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message);
    }
  }
);

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    list: [],
    loading: false,
    error: null,
    filters: {
      hcp_name: '',
      interaction_type: '',
      keyword: '',
    },
    selectedInteraction: null,
  },
  reducers: {
    setFilters: (state, action) => {
      state.filters = { ...state.filters, ...action.payload };
    },
    clearFilters: (state) => {
      state.filters = { hcp_name: '', interaction_type: '', keyword: '' };
    },
    setSelectedInteraction: (state, action) => {
      state.selectedInteraction = action.payload;
    },
    clearSelectedInteraction: (state) => {
      state.selectedInteraction = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(addInteraction.pending, (state) => {
        state.loading = true;
      })
      .addCase(addInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.list.unshift(action.payload);
      })
      .addCase(addInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(updateInteraction.pending, (state) => {
        state.loading = true;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.list.findIndex(item => item.id === action.payload.id);
        if (index !== -1) {
          state.list[index] = action.payload;
        }
        if (state.selectedInteraction?.id === action.payload.id) {
          state.selectedInteraction = null;
        }
      })
      .addCase(updateInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(removeInteraction.pending, (state) => {
        state.loading = true;
      })
      .addCase(removeInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.list = state.list.filter(item => item.id !== action.payload);
      })
      .addCase(removeInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const { setFilters, clearFilters, setSelectedInteraction, clearSelectedInteraction } = interactionSlice.actions;
export default interactionSlice.reducer;
