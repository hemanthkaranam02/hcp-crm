import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API = 'http://127.0.0.1:8000/api';

// Async thunks
export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async () => {
  const res = await axios.get(`${API}/interactions`);
  return res.data;
});

export const createInteraction = createAsyncThunk('interactions/create', async (data) => {
  const res = await axios.post(`${API}/interactions`, data);
  return res.data;
});

export const updateInteraction = createAsyncThunk('interactions/update', async ({ id, data }) => {
  const res = await axios.put(`${API}/interactions/${id}`, data);
  return res.data;
});

export const deleteInteraction = createAsyncThunk('interactions/delete', async (id) => {
  await axios.delete(`${API}/interactions/${id}`);
  return id;
});

export const sendChatMessage = createAsyncThunk('interactions/chat', async (payload) => {
  const res = await axios.post(`${API}/chat`, payload);
  return res.data;
});

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    list: [],
    loading: false,
    error: null,
    chatHistory: [],
    chatLoading: false,
    lastActionTaken: null,
    lastChatReply: null,
  },
  reducers: {
    clearChatHistory: (state) => {
      state.chatHistory = [];
    },
    addChatMessage: (state, action) => {
      state.chatHistory.push(action.payload);
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => { state.loading = true; })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.list.unshift(action.payload);
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.list.findIndex(i => i.id === action.payload.id);
        if (idx !== -1) state.list[idx] = action.payload;
      })
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.list = state.list.filter(i => i.id !== action.payload);
      })
      .addCase(sendChatMessage.pending, (state) => { state.chatLoading = true; })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.chatLoading = false;
        state.chatHistory = action.payload.conversation_history;
        state.lastActionTaken = action.payload.action_taken;
        state.lastChatReply = action.payload.reply;
      })
      .addCase(sendChatMessage.rejected, (state) => { state.chatLoading = false; });
  },
});

export const { clearChatHistory, addChatMessage } = interactionSlice.actions;
export default interactionSlice.reducer;