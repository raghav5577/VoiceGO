# Multilingual Voice Agent

Real-time voice agent with Hindi/English (Hinglish) support, powered by VAANI-tuned Whisper ASR and Gemini 3.1 Pro.

## Features

- 🎤 **Real-time Speech Recognition** - Whisper fine-tuned on VAANI dataset for Hindi/English
- 🧠 **Intelligent Responses** - Gemini 3.1 Pro for natural conversation
- 🔊 **Multilingual TTS** - XTTSv2 for natural speech synthesis
- ⚡ **Low Latency** - < 2 second end-to-end response time
- 🌐 **WebSocket Streaming** - Bidirectional audio streaming

## Architecture

```
Audio Input → VAD → ASR (Whisper) → Gemini 3.1 Pro → TTS (XTTSv2) → Audio Output
```

### Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| VAD | Silero VAD | Detect speech start/end |
| ASR | Whisper + VAANI | Transcribe Hindi/English speech |
| LLM | Gemini 3.1 Pro | Generate responses |
| TTS | XTTSv2 | Synthesize speech output |

## Quick Start

### Prerequisites

- Python 3.10+
- FFMPEG (for audio processing)
- Gemini API key

### Installation

```bash
# Clone and setup
cd v2
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
make install  # or: pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### Running the Server

```bash
# Development mode
make run

# Production mode
make run-prod

# With Docker
make docker-build
make docker-run
```

### WebSocket API

Connect to the voice agent via WebSocket:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/voice-agent');

// Send audio chunks (PCM 16kHz mono)
ws.send(audioChunk);

// Receive audio response
ws.onmessage = (event) => {
  playAudio(event.data);
};
```

## Development

### Setup Dev Environment

```bash
make install-dev
```

### Run Tests

```bash
make test          # All tests with coverage
make test-unit     # Unit tests only
make test-integration  # Integration tests only
```

### Code Quality

```bash
make lint          # Run linter
make lint-fix      # Auto-fix linting issues
make format        # Format code
make type-check    # Run type checker
make check         # All checks
```

## Project Structure

```
v2/
├── api/           # FastAPI server and WebSocket handlers
├── config/        # Settings and logging configuration
├── core/          # Pipeline orchestration and events
├── data/          # Dataset storage and processing scripts
├── llm/           # Gemini client and prompts
├── models/        # ASR, VAD, TTS model wrappers
├── tests/         # Unit and integration tests
└── utils/         # Audio utilities and helpers
```

## Configuration

All settings can be configured via environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | - | Gemini API key (required) |
| `LOG_LEVEL` | INFO | Logging level |
| `VAD_THRESHOLD` | 0.5 | VAD sensitivity |
| `SILENCE_DURATION_MS` | 600 | Silence threshold for speech end |
| `SUPPORTED_LANGUAGES` | hi,en | Supported language codes |

## Training (Optional)

The ASR model can be fine-tuned on the VAANI dataset:

```bash
# Download VAANI dataset
python data/scripts/download_vaani.py

# Preprocess audio
python data/scripts/preprocess.py

# Fine-tune Whisper (requires GPU)
python models/asr/train_whisper_lora.py
```

## API Reference

### Health Check
- `GET /health` - Server health status
- `GET /ready` - Readiness probe
- `GET /metrics` - Prometheus metrics

### WebSocket
- `WS /ws/voice-agent` - Bidirectional audio streaming

## License

MIT

## Acknowledgements

- [VAANI Dataset](https://vaani.iisc.ac.in/) - Indian language speech data
- [OpenAI Whisper](https://github.com/openai/whisper) - ASR model
- [Coqui TTS](https://github.com/coqui-ai/TTS) - Text-to-speech
- [Google Gemini](https://ai.google.dev/) - LLM API
