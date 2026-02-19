#!/bin/sh

# Pull the model with formatted output
echo "Starting to pull gemma:2b model..."
curl -X POST http://ollama:11434/api/pull -d '{"name": "gemma:2b"}' | while read -r line; do
    # Parse the JSON line
    status=$(echo "$line" | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
    completed=$(echo "$line" | grep -o '"completed":[0-9]*' | cut -d':' -f2)
    total=$(echo "$line" | grep -o '"total":[0-9]*' | cut -d':' -f2)
    
    if [ ! -z "$completed" ] && [ ! -z "$total" ]; then
        # Calculate percentage
        percentage=$((completed * 100 / total))
        # Convert to MB for better readability
        completed_mb=$((completed / 1024 / 1024))
        total_mb=$((total / 1024 / 1024))
        echo "Downloading model: ${percentage}% (${completed_mb}MB / ${total_mb}MB)"
    elif [ ! -z "$status" ]; then
        echo "Status: $status"
    fi
done

# Start the API
echo "Model download complete. Starting API..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 