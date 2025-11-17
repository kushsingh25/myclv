// backend/server.js

const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const clvRoutes = require('./routes/clvRoutes');

const app = express();
const PORT = process.env.PORT || 5000;
const MONGO_URI = 'mongodb://localhost:27017/clv_dashboard_db'; // Change this if needed

// Middleware
app.use(cors()); // Allows frontend to make requests
app.use(express.json()); // Parses incoming JSON data

// MongoDB Connection (Necessary for a real MERN app, even if not fully used yet)
mongoose.connect(MONGO_URI)
  .then(() => console.log('MongoDB connected successfully'))
  .catch(err => console.error('MongoDB connection error:', err));

// Routes
app.use('/api', clvRoutes);

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});