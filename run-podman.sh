#!/bin/bash
# Helper script to run the field status monitor with Podman

set -e

IMAGE_NAME="field-status-monitor"
CONTAINER_NAME="field-status-monitor"

# Build the image
echo "Building Podman image..."
podman build -f Containerfile -t $IMAGE_NAME .

# Stop and remove existing container if it exists
if podman ps -a --format "{{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
    echo "Stopping existing container..."
    podman stop $CONTAINER_NAME 2>/dev/null || true
    echo "Removing existing container..."
    podman rm $CONTAINER_NAME 2>/dev/null || true
fi

# Run the container
echo "Starting container..."
podman run -d \
    --name $CONTAINER_NAME \
    --restart unless-stopped \
    -v "$(pwd)/config.json:/app/config.json:ro" \
    -v "$(pwd)/.env:/app/.env:ro" \
    -v "$(pwd)/field_status.json:/app/field_status.json:rw" \
    -e TZ=America/New_York \
    $IMAGE_NAME

echo ""
echo "Container started successfully!"
echo ""
echo "Useful commands:"
echo "  View logs:     podman logs -f $CONTAINER_NAME"
echo "  Stop:          podman stop $CONTAINER_NAME"
echo "  Start:         podman start $CONTAINER_NAME"
echo "  Remove:        podman rm -f $CONTAINER_NAME"
echo "  Shell access:  podman exec -it $CONTAINER_NAME /bin/bash"
