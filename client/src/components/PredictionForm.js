// client/src/components/PredictionForm.js

import React, { useState } from 'react';
import axios from 'axios';

const PredictionForm = () => {
  const [formData, setFormData] = useState({
    frequency: 10,
    recency: 300,
    T: 365,
    avg_transaction_value: 50.00,
    prediction_months: 6,
  });
  const [clvResult, setClvResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: parseFloat(e.target.value) || 0 });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setClvResult(null);

    try {
      // API call to the Express backend, which forwards to FastAPI
      const response = await axios.post('http://localhost:5000/api/predict', formData);
      setClvResult(response.data);
    } catch (error) {
      console.error('Prediction failed:', error.response?.data?.error || error.message);
      setClvResult({ error: error.response?.data?.error || 'Could not connect to service.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '20px', maxWidth: '600px', margin: 'auto' }}>
      <h2>Customer Lifetime Value Predictor</h2>
      <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '10px' }}>
        {Object.keys(formData).map(key => (
          <div key={key}>
            <label>{key.replace('_', ' ').toUpperCase()}:</label>
            <input
              type="number"
              name={key}
              value={formData[key]}
              onChange={handleChange}
              step="0.01"
              required
              style={{ padding: '8px', width: '100%', boxSizing: 'border-box' }}
            />
          </div>
        ))}
        <button type="submit" disabled={loading} style={{ padding: '10px', backgroundColor: loading ? '#ccc' : 'blue', color: 'white', border: 'none' }}>
          {loading ? 'Predicting...' : 'Predict CLV'}
        </button>
      </form>

      {clvResult && (
        <div style={{ marginTop: '20px', padding: '15px', border: '1px solid #ccc' }}>
          {clvResult.error ? (
            <p style={{ color: 'red' }}>Error: {clvResult.error}</p>
          ) : (
            <>
              <h3>Predicted CLV:</h3>
              <p style={{ fontSize: '1.5em', fontWeight: 'bold' }}>
                $ {clvResult.predicted_clv_score}
              </p>
              <p>Prediction Horizon: {clvResult.prediction_horizon_months} months</p>
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default PredictionForm;