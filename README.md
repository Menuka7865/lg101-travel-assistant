# 🌍 Travel Assistant Agent

An intelligent AI-powered travel planning assistant built with **LangGraph** and **LangChain** that helps users plan their trips by checking weather, finding flights and hotels, calculating budgets, and providing city information.

## ✨ Features

### Core Capabilities

- **🌤️ Weather Information**: Real-time weather data for destinations
- **✈️ Flight Search**: Find available flights with pricing and schedules
- **🏨 Hotel Search**: Browse hotel options with ratings and pricing
- **💰 Budget Calculation**: Automatic trip cost breakdown and budget tracking
- **🏙️ City Information**: Get detailed information about travel destinations
- **💬 Conversational AI**: Natural language interaction for planning

### Advanced Features

- **Multi-Provider LLM Support**: Switch between OpenAI GPT-4 and Google Gemini
- **Memory & Persistence**: Remembers conversation history with thread-based sessions
- **Human-in-the-Loop**: Approval workflow for sensitive operations (bookings)
- **Tool Routing**: Intelligent routing between safe and sensitive operations
- **Flexible Configuration**: Easy provider and model switching via environment variables

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) - Fast Python package and project manager
- API key from one of the supported providers:
  - **OpenAI**: For GPT-4 models
  - **Google Generative AI**: For Gemini models

### Installation

1. **Clone the repository**

   ```bash
   cd Travel-Assistant-Agent
   ```

2. **Install dependencies with uv**

   ```bash
   uv sync
   ```

   This will install all dependencies specified in `pyproject.toml` and create a virtual environment automatically.

### Environment Setup

1. **Copy the example environment file**

   ```bash
   copy .env.example .env
   ```

   Or on macOS/Linux:

   ```bash
   cp .env.example .env
   ```

2. **Add your API keys to `.env`**

   **For OpenAI:**

   ```dotenv
   MODEL_PROVIDER=openai
   OPENAI_API_KEY=your_openai_api_key_here
   MODEL_NAME=gpt-4-turbo
   ```

   **For Google Generative AI:**

   ```dotenv
   MODEL_PROVIDER=google_genai
   GOOGLE_API_KEY=your_google_api_key_here
   MODEL_NAME=gemini-2.0-flash-exp
   ```

3. **Optional: LangSmith Configuration** (for debugging and monitoring)
   ```dotenv
   LANGSMITH_TRACING=true
   LANGSMITH_API_KEY=your_langsmith_api_key_here
   LANGSMITH_PROJECT="travel-assistant-dev"
   ```

## 🎯 How to Run

### Interactive Chat Mode

Start the travel assistant in interactive mode:

```bash
uv run main.py
```

Then you can interact with the agent:

```
--- Starting Travel Assistant (Thread: 550e8400-e29b-41d4-a716-446655440000) ---
Type 'exit' or 'quit' to stop.

User: I want to plan a trip to Paris for 5 days with a budget of $5000

--- Agent Thinking ---
Assistant: I'd be happy to help you plan your Paris trip! Let me gather some information and find the best options for you.

[Tool Calls]: [search_flights, get_weather, search_hotels]
```
