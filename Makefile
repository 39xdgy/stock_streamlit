IMAGE_NAME ?= stock-streamlit
CONTAINER_NAME ?= stock-streamlit
PORT ?= 8501
VENV_DIR := .venv
PYTHON := $(VENV_DIR)/bin/python
PIP := $(VENV_DIR)/bin/pip

.PHONY: run install clean kill-port docker-build docker-run docker-stop

# Main run target - automatically installs dependencies and runs the app
run: install
	@echo "🚀 Starting Streamlit app..."
	$(PYTHON) -m streamlit run main.py --server.port=$(PORT)

# Kill process on port 8501
kill-port:
	@echo "🛑 Killing process on port $(PORT)..."
	@lsof -ti:$(PORT) | xargs kill -9 2>/dev/null || true
	@echo "✅ Port $(PORT) is now free"

# Install dependencies in virtual environment
install: $(VENV_DIR)
	@echo "📦 Installing/updating dependencies..."
	$(PIP) install --upgrade pip --quiet
	$(PIP) install -r requirements.txt
	@echo "✅ Dependencies installed!"

# Create virtual environment if it doesn't exist
$(VENV_DIR):
	@echo "🔧 Creating virtual environment..."
	python3 -m venv $(VENV_DIR)

# Clean virtual environment
clean:
	@echo "🧹 Cleaning up..."
	rm -rf $(VENV_DIR)
	rm -rf __pycache__
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Docker targets (optional)
docker-build:
	@command -v docker >/dev/null 2>&1 || { \
	  echo "❌ Docker not found. Install Docker Desktop:"; \
	  echo "   https://docs.docker.com/desktop/install/mac/"; \
	  exit 1; \
	}
	docker build -t $(IMAGE_NAME) .

docker-run: docker-build docker-stop
	@command -v docker >/dev/null 2>&1 || { \
	  echo "❌ Docker not found."; \
	  exit 1; \
	}
	docker run --rm \
		--name $(CONTAINER_NAME) \
		-p $(PORT):8501 \
		-e STREAMLIT_SERVER_PORT=8501 \
		-e STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
		$(IMAGE_NAME)

docker-stop:
	-@docker rm -f $(CONTAINER_NAME) >/dev/null 2>&1 || true

docker-clean: docker-stop
	-@docker rmi $(IMAGE_NAME) >/dev/null 2>&1 || true


