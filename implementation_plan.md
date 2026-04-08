Project: Real-Time Multilingual Voice Agent Pipeline
Architecture Overview

Audio Stream (User) -> VAD + LID (Language ID) -> ASR (VAANI-tuned) -> Text Transcript -> Gemini 3.1 Pro API -> Text Response -> Multilingual TTS -> Audio Stream (Output)
Core Tech Stack

    Audio Streaming: WebSockets or WebRTC, Silero VAD

    ASR Base: Whisper (fine-tuned with LoRA on VAANI) or NVIDIA Canary

    LLM Engine: Gemini 3.1 Pro (via google-genai SDK)

    TTS Base: XTTSv2 or Bark (capable of voice cloning and multilingual generation)

    Orchestration: Python asyncio, FastAPI

Phase 1: ASR Layer Customization (VAANI Dataset)

Objective: Fine-tune an open-weights ASR model to handle specific local languages and dialects.

    Task 1.1: Data Preprocessing Pipeline

        Action: Write a Python script to download, extract, and normalize the VAANI dataset.

        Specs: Convert all audio to 16kHz, mono-channel .wav. Map transcription text to a standardized JSONL format ({"audio_path": "...", "text": "...", "language": "hi-IN"}).

    Task 1.2: Model Fine-Tuning

        Action: Implement a Hugging Face transformers training script using Parameter-Efficient Fine-Tuning (PEFT/LoRA).

        Specs: Target the openai/whisper-small or whisper-base model. Train on the curated VAANI dataset, optimizing for the lowest possible Word Error Rate (WER) on code-switched (e.g., Hinglish) inputs.

    Task 1.3: Inference Optimization

        Action: Export the fine-tuned model using ONNX or TensorRT for low-latency inference.

Phase 2: Input Streaming & Language Identification (LID)

Objective: Capture user speech, detect when they stop speaking, and identify the language instantly.

    Task 2.1: Voice Activity Detection (VAD)

        Action: Implement Silero VAD to monitor the incoming audio stream.

        Specs: Buffer audio chunks. Trigger the "speech start" event when someone speaks, and the "speech end" event after a 500ms - 800ms silence threshold.

    Task 2.2: Zero-Shot LID & Transcription

        Action: Pass the buffered audio to the fine-tuned ASR model.

        Specs: Extract the detected language token (e.g., <|hi|>, <|ta|>) and the transcribed text string.

Phase 3: Gemini 3.1 Pro Integration (The Agentic Brain)

Objective: Process the transcribed text, maintain conversational memory, and generate a culturally and linguistically appropriate response.

    Task 3.1: Context & Prompt Engineering

        Action: Construct a dynamic system prompt injecting the detected language.

        Specs: Format prompt: "You are a customer support voice agent. The user is speaking [Detected Language]. Reply seamlessly in [Detected Language] using natural, spoken-style phrasing. Keep responses concise for real-time TTS."

    Task 3.2: Asynchronous API Calls

        Action: Implement the google-genai SDK to send the transcript and conversation history to Gemini 3.1 Pro.

        Specs: Use asyncio to prevent blocking the main thread. Enable streaming responses (stream=True) so the TTS engine can start processing the first sentence before the LLM finishes the whole thought.

Phase 4: Text-to-Speech (TTS) Layer

Objective: Convert Gemini's text output into a natural-sounding voice in the user's local language.

    Task 4.1: Multilingual TTS Instantiation

        Action: Deploy a local TTS model (like Coqui XTTSv2) capable of cross-lingual voice generation.

        Specs: Map the language code detected in Phase 2 to the corresponding TTS language ID.

    Task 4.2: Stream Processing

        Action: Implement a text-chunking function.

        Specs: As the Gemini stream yields text, split it by sentence-ending punctuation (., ?, !, । for Hindi). Feed complete sentences to the TTS engine immediately to minimize Time-to-First-Audio (TTFA).

Phase 5: Orchestration & WebSocket API

Objective: Bind the components together into a deployable server.

    Task 5.1: FastAPI WebSocket Endpoint

        Action: Create an endpoint /ws/voice-agent.

        Specs: Handle bidirectional streaming. Receive raw PCM audio bytes from the client, pass them through the VAD -> ASR -> Gemini -> TTS pipeline, and stream the generated PCM audio bytes back to the client continuously.
