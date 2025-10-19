# Architecture & Design Document

## Overview

The WhatsApp Summarizer Bot is designed as a modular, scalable system that receives WhatsApp messages, stores them, and generates AI-powered summaries on demand or on a schedule.

## System Components

### 1. Main Application (`main.py`)
- **Flask Web Server**: Exposes webhook endpoint for Twilio
- **Initialization**: Sets up all components and validates configuration
- **Endpoints**:
  - `POST /webhook`: Receives messages from Twilio
  - `GET /health`: Health check endpoint
  - `GET /`: API information

### 2. Configuration (`config.py`)
- **Environment Management**: Loads and validates all environment variables
- **Multi-Provider Support**: Handles different LLM provider configurations
- **Validation**: Ensures required configurations are present before startup

### 3. Database Layer (`database.py`)
- **ORM**: SQLAlchemy for database operations
- **Models**: Message model with fields for SID, sender, recipient, body, timestamp
- **Operations**:
  - `save_message()`: Store incoming messages
  - `get_messages_since()`: Retrieve messages from last X hours
  - `clear_old_messages()`: Cleanup old data

### 4. LLM Service (`llm_service.py`)
- **Abstract Provider Pattern**: Base class for all LLM providers
- **Supported Providers**:
  - **OpenAI**: GPT-3.5, GPT-4, GPT-4 Turbo
  - **Claude**: Claude 3 (Sonnet, Opus, Haiku)
  - **Gemini**: Google's Gemini Pro
  - **Local**: Ollama, LM Studio, or any OpenAI-compatible API
- **Unified Interface**: Single `summarize()` method across all providers

### 5. WhatsApp Client (`whatsapp_client.py`)
- **Twilio Integration**: Send/receive WhatsApp messages
- **Message Formatting**: Specialized methods for summaries, errors, help
- **Error Handling**: Graceful degradation on API failures

### 6. Bot Handler (`bot_handler.py`)
- **Command Parser**: Regex-based command extraction
- **Message Router**: Directs commands to appropriate handlers
- **Summary Generator**: Orchestrates LLM and database for summaries
- **Supported Commands**:
  - `/botname Xhr`: On-demand summary
  - `/botname help`: Usage information

### 7. Scheduler (`scheduler.py`)
- **Background Thread**: Runs independently of webhook server
- **Daily Summaries**: Sends scheduled summaries to configured numbers
- **Time-based Triggers**: Uses `schedule` library for cron-like functionality

## Data Flow

### Incoming Message Flow
```
WhatsApp User
    ↓
Twilio API (receives message)
    ↓
POST /webhook (Flask)
    ↓
BotCommandHandler.handle_message()
    ↓
Database.save_message() (always)
    ↓
[If command detected]
    ↓
Command Parser
    ↓
[If summary command]
    ↓
Database.get_messages_since()
    ↓
LLMService.summarize_messages()
    ↓
WhatsAppClient.send_summary()
    ↓
Twilio API
    ↓
WhatsApp User (receives summary)
```

### Daily Summary Flow
```
Scheduler (23:59 UTC)
    ↓
[For each TARGET_NUMBER]
    ↓
BotCommandHandler.generate_daily_summary()
    ↓
Database.get_messages_since(24 hours)
    ↓
LLMService.summarize_messages()
    ↓
WhatsAppClient.send_daily_summary()
    ↓
Twilio API
    ↓
WhatsApp User
```

## Design Patterns

### 1. Factory Pattern
- **LLMService**: Creates appropriate provider based on configuration
- Benefits: Easy to add new LLM providers

### 2. Strategy Pattern
- **LLMProvider**: Different strategies for different LLM APIs
- Benefits: Swap providers without changing client code

### 3. Repository Pattern
- **Database**: Abstracts data access layer
- Benefits: Easy to switch database implementations

### 4. Dependency Injection
- **Components**: All major components injected into BotHandler
- Benefits: Testability and loose coupling

## Scalability Considerations

### Current Implementation
- Single-threaded Flask server
- SQLite database
- In-memory scheduler
- Suitable for: Personal use, small teams (< 100 users)

### Scaling Options

#### Medium Scale (100-1,000 users)
- Replace SQLite with PostgreSQL/MySQL
- Use Gunicorn with multiple workers
- Redis for caching/rate limiting

#### Large Scale (1,000+ users)
- Separate webhook receiver from message processor
- Message queue (RabbitMQ/Redis) for async processing
- Distributed task queue (Celery)
- Load balancer for multiple instances
- Separate scheduler service

## Security Considerations

### Current Implementation
- Environment-based secrets (not hardcoded)
- Docker isolation
- No user authentication (Twilio handles this)

### Production Enhancements
- Twilio signature verification
- HTTPS only (with reverse proxy)
- Rate limiting
- Input sanitization
- API key rotation
- Audit logging

## Monitoring & Observability

### Built-in
- Console logging
- Flask request logs
- Health check endpoint

### Recommended Additions
- Structured logging (JSON format)
- Application monitoring (Sentry, DataDog)
- Metrics (Prometheus)
- Alerting (on failures, high error rates)

## Testing Strategy

### Unit Tests (Recommended)
- `test_config.py`: Configuration validation
- `test_database.py`: Database operations
- `test_llm_service.py`: LLM provider mocking
- `test_bot_handler.py`: Command parsing logic

### Integration Tests
- Webhook endpoint testing
- End-to-end message flow
- LLM API integration

### Manual Testing
- Send test messages via WhatsApp
- Verify summaries are accurate
- Test edge cases (no messages, long time periods)

## Deployment Strategies

### Development
- Local Docker Compose
- ngrok for webhook tunneling
- Local LLM for cost-free testing

### Staging
- Cloud VM with Docker
- Environment parity with production
- Test data only

### Production
- Container orchestration (Docker Swarm/K8s) or
- Managed container service (ECS, Cloud Run) or
- Traditional VPS with Docker Compose
- CI/CD pipeline (GitHub Actions, GitLab CI)
- Automated backups
- Blue-green deployment

## Cost Optimization

### LLM Costs
- Use GPT-3.5 instead of GPT-4 (10x cheaper)
- Implement caching for similar queries
- Limit message context length
- Consider local LLMs (free, but requires GPU)

### Infrastructure Costs
- Start with smallest instance size
- Scale up based on metrics
- Use spot instances where available
- Implement auto-scaling

## Future Enhancements

### Features
- Multi-language support
- Custom summary templates
- Message filtering (by keyword, sender)
- Analytics dashboard
- Group chat support
- Audio/image message handling

### Technical
- GraphQL API
- WebSocket for real-time updates
- Mobile app for configuration
- Admin panel
- Multi-tenancy support

## Technology Stack

### Languages
- Python 3.11+

### Frameworks
- Flask (web server)
- SQLAlchemy (ORM)

### APIs
- Twilio (WhatsApp)
- OpenAI/Anthropic/Google (LLMs)

### DevOps
- Docker
- Docker Compose

### Libraries
- `python-dotenv`: Environment management
- `schedule`: Task scheduling
- `requests`: HTTP client

## License & Attribution

This is an open-source project. See LICENSE file for details.

---

**Last Updated**: October 2025
**Version**: 1.0.0
