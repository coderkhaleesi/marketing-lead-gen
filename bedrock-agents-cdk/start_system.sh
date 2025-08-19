#!/bin/bash
# Start Complete Thrads.ai System
# Activates virtual environment and starts both runtime and frontend

echo "🚀 Starting Thrads.ai Complete System..."
echo

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run:"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if required packages are installed
python3 -c "import streamlit, strands" 2>/dev/null || {
    echo "❌ Required packages not installed. Installing..."
    pip install -r requirements.txt
    pip install -r requirements_streamlit.txt
}

echo "✅ Environment ready"
echo

# Function to start runtime
start_runtime() {
    echo "🐝 Starting Swarm Runtime..."
    export PYTHONPATH=".:src:$PYTHONPATH"
    python3 scripts/start_runtime.py
}

# Function to start frontend
start_frontend() {
    echo "🎨 Starting Streamlit Frontend..."
    sleep 3  # Wait for runtime to start
    export PYTHONPATH=".:src:$PYTHONPATH"
    python3 scripts/start_frontend.py
}

# Check command line argument
if [ "$1" = "runtime" ]; then
    start_runtime
elif [ "$1" = "frontend" ]; then
    start_frontend
else
    echo "📋 Usage:"
    echo "   ./start_system.sh runtime    # Start only swarm runtime"
    echo "   ./start_system.sh frontend   # Start only frontend"
    echo
    echo "🚀 To start complete system:"
    echo "   Terminal 1: ./start_system.sh runtime"
    echo "   Terminal 2: ./start_system.sh frontend"
    echo
    echo "Or manually with venv activated:"
    echo "   source venv/bin/activate"
    echo "   export PYTHONPATH=\".:src:\$PYTHONPATH\""
    echo "   python3 scripts/start_runtime.py"
    echo "   python3 scripts/start_frontend.py"
fi