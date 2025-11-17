# ~/Desktop/myclv/start_all.sh

#!/bin/bash

# --- Configuration ---
# Set the project's root directory
PROJECT_ROOT=$(pwd)
FASTAPI_PORT=8000
EXPRESS_PORT=5000
REACT_PORT=3000

echo "Starting the MERN-FastAPI CLV application..."

# --- 1. Start the ML Backend (FastAPI) ---
echo "1. Starting Python FastAPI ML service (Port $FASTAPI_PORT)..."
cd "$PROJECT_ROOT/ml_backend" || { echo "Error: ml_backend directory not found."; exit 1; }
# Assuming your ML file is named 'clv_model_service.py'
# Note: Using '&' runs the process in the background. 'nohup' prevents it from stopping 
# if you close the terminal, and '2>&1' redirects errors to the output log.
nohup uvicorn clv_model_service:app --host 0.0.0.0 --port $FASTAPI_PORT --reload & 
FASTAPI_PID=$!
echo "   FastAPI started with PID $FASTAPI_PID"
cd "$PROJECT_ROOT"

# --- 2. Start the Express Backend (Node.js) ---
echo "2. Starting Node/Express Backend (Port $EXPRESS_PORT)..."
cd "$PROJECT_ROOT/backend" || { echo "Error: backend directory not found."; exit 1; }
nohup node server.js &
EXPRESS_PID=$!
echo "   Express started with PID $EXPRESS_PID"
cd "$PROJECT_ROOT"

# --- 3. Start the React Frontend ---
echo "3. Starting React Frontend (Port $REACT_PORT)..."
cd "$PROJECT_ROOT/client" || { echo "Error: client directory not found."; exit 1; }
nohup npm start &
REACT_PID=$!
echo "   React started with PID $REACT_PID"
cd "$PROJECT_ROOT"

# --- Summary and Cleanup Script ---
echo "------------------------------------------------------"
echo "All services are running in the background."
echo "FastAPI PID: $FASTAPI_PID (Logs in ml_backend/nohup.out)"
echo "Express PID: $EXPRESS_PID (Logs in backend/nohup.out)"
echo "React PID:   $REACT_PID (Logs in client/nohup.out)"
echo "------------------------------------------------------"
echo "You can access the application at: http://localhost:$REACT_PORT"
echo ""
echo "To STOP all services, run the following command in your terminal:"
echo "kill $FASTAPI_PID $EXPRESS_PID $REACT_PID"