🛒 MERN-FastAPI Customer Lifetime Value (CLV) Shopping App

This project implements a full-stack e-commerce application where the primary feature is the real-time calculation and tier assignment of a customer's Customer Lifetime Value (CLV).

The system uses three distinct services:

Frontend (React): A simple shopping interface and a key User Profile view.

Backend (Express/Node): Handles user authentication, MongoDB data retrieval (transactions), performs the RFT calculation, and acts as a proxy to the CLV Model.

ML Backend (FastAPI/Python): Hosts the trained CLV model (BG/NBD and Gamma-Gamma) to predict CLV and assign a loyalty tier (Bronze, Silver, Gold, Platinum, Diamond).

🌳 Project Structure

ecommerce_clv_app/
├── ml_backend/                   # Python CLV Service (Port 8000)
│   ├── trained_models/           # Stores the BG/NBD and Gamma-Gamma .pkl models
│   └── clv_model_service.py      # FastAPI entry point, prediction logic, and tiering
├── backend/                      # Node/Express Service (Port 5000)
│   ├── models/                   # MongoDB Schemas (User, Transaction)
│   ├── routes/                   # API endpoints (profileRoutes.js)
│   ├── utils/
│   │   └── clvCalculations.js    # Logic to convert raw transactions into RFT metrics
│   └── server.js                 # Express server setup and MongoDB connection
└── client/                       # React Frontend (Port 3000)
    └── src/
        ├── components/
        │   └── UserProfile.js    # Core component displaying CLV and Tier
        └── App.js


🚀 How to Run the Project (3-Step Guide)

Prerequisites: You must have Node.js, npm, Python 3, pip, and a local MongoDB instance running.

Step 1: Initialize the Python CLV Backend (FastAPI)

Navigate: Open a terminal and go to the ml_backend directory.

cd ml_backend


Install Dependencies:

pip install -r requirements.txt  # Assuming requirements.txt exists
# If not, use: pip install fastapi uvicorn pandas dill lifetimes


Ensure Models Exist: You must have the bg_nbd_fitter.pkl and gamma_gamma_fitter.pkl files inside the trained_models directory. If they don't exist, you must run a separate training script first.

Start Service: Run the FastAPI server.

uvicorn clv_model_service:app --host 0.0.0.0 --port 8000 --reload


Status: This service should now be running at http://localhost:8000.

Step 2: Initialize the Express Backend (Node/MongoDB)

Navigate: Open a second terminal and go to the backend directory.

cd ../backend


Install Dependencies:

npm install


Start Service: Run the Express server.

node server.js


Status: The server should confirm 'MongoDB connected successfully' and 'Server running on port 5000'.

Step 3: Initialize the React Frontend

Navigate: Open a third terminal and go to the client directory.

cd ../client


Install Dependencies:

npm install


Start App: Run the React development server.

npm start


Status: The application should automatically open in your browser at http://localhost:3000.

⚠️ Important Testing Notes

Test User ID: The client/src/components/UserProfile.js is currently hardcoded with a TEST_USER_ID. You must:

Manually insert a test user into your MongoDB users collection.

Insert several test transactions into the transactions collection associated with that user's ID.

Update the TEST_USER_ID variable in the React component with the actual MongoDB _id of your test user.

CLV Prediction: If the FastAPI service fails to find the model files (.pkl), the Express server will return a 500 error, and the React front-end will display: "Failed to update CLV. Models not loaded. Run training."
