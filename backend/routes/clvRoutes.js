// backend/routes/clvRoutes.js

const express = require('express');
const router = express.Router();
const axios = require('axios'); // Used to communicate with FastAPI
const FASTAPI_URL = 'http://127.0.0.1:8000'; // FastAPI server address

// Route to get a CLV prediction
router.post('/predict', async (req, res) => {
    // req.body should contain {frequency, recency, T, avg_transaction_value, prediction_months}
    try {
        // Forward the request body directly to the FastAPI prediction service
        const fastApiRes = await axios.post(`${FASTAPI_URL}/predict_clv`, req.body);
        
        // Respond to the frontend with the prediction data
        res.status(200).json(fastApiRes.data);

    } catch (error) {
        console.error('Error contacting FastAPI:', error.message);
        // Handle case where FastAPI is down or returns an error
        const status = error.response ? error.response.status : 503;
        const message = error.response ? error.response.data.detail : 'Service Unavailable (FastAPI)';
        res.status(status).json({ error: message });
    }
});

// Route to fetch a list of customers (Placeholder for MongoDB interaction)
router.get('/customers', (req, res) => {
    // In a real app, this would query the MongoDB for customer data
    const dummyCustomers = [
        { id: 1, name: 'Alice', frequency: 10, recency: 300, T: 365, avg_transaction_value: 55.50 },
        { id: 2, name: 'Bob', frequency: 1, recency: 10, T: 30, avg_transaction_value: 120.00 },
    ];
    res.status(200).json(dummyCustomers);
});

module.exports = router;