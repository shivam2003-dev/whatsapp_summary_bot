# Testing Guide 🧪

## Local Testing Without Twilio

You can test the bot components locally without needing a Twilio account or WhatsApp.

### 1. Test LLM Service

```python
# test_llm.py
from llm_service import LLMService

service = LLMService()

messages = [
    {'timestamp': '2024-01-01 10:00:00', 'from': 'User1', 'body': 'Hello!'},
    {'timestamp': '2024-01-01 10:05:00', 'from': 'User2', 'body': 'Hi there!'},
    {'timestamp': '2024-01-01 10:10:00', 'from': 'User1', 'body': 'How are you?'},
]

summary = service.summarize_messages(messages)
print(summary)
```

### 2. Test Database Operations

```python
# test_db.py
from database import Database
from datetime import datetime

db = Database()

# Save a message
db.save_message(
    message_sid='TEST123',
    from_number='whatsapp:+1234567890',
    to_number='whatsapp:+14155238886',
    body='Test message',
    timestamp=datetime.utcnow()
)

# Retrieve messages
messages = db.get_messages_since(hours=1)
print(f"Found {len(messages)} messages")
for msg in messages:
    print(f"{msg.timestamp}: {msg.body}")
```

### 3. Test Command Parser

```python
# test_commands.py
from bot_handler import BotCommandHandler
from database import Database
from llm_service import LLMService
from whatsapp_client import WhatsAppClient

db = Database()
llm = LLMService()
wa = WhatsAppClient()
handler = BotCommandHandler(db, llm, wa)

# Test command parsing
test_commands = [
    '/summarizer 3hr',
    '/summarizer help',
    '/summarizer 24hr',
    'regular message',
]

for cmd in test_commands:
    result = handler.parse_command(cmd)
    print(f"{cmd} -> {result}")
```

### 4. Test Webhook Endpoint

```bash
# Start the bot
python main.py

# In another terminal, simulate Twilio webhook
curl -X POST http://localhost:5000/webhook \
  -d "MessageSid=TEST123456" \
  -d "From=whatsapp:+1234567890" \
  -d "To=whatsapp:+14155238886" \
  -d "Body=/summarizer help"
```

## Testing with Local LLM

For cost-free testing, use a local LLM:

### Option 1: Ollama

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama2

# Run Ollama server
ollama serve

# Configure .env
LLM_PROVIDER=local
LOCAL_LLM_BASE_URL=http://localhost:11434/v1
LOCAL_LLM_MODEL=llama2
```

### Option 2: LM Studio

1. Download [LM Studio](https://lmstudio.ai/)
2. Download a model (e.g., Mistral 7B)
3. Start local server
4. Configure .env:
```env
LLM_PROVIDER=local
LOCAL_LLM_BASE_URL=http://localhost:1234/v1
LOCAL_LLM_MODEL=mistral-7b-instruct
```

## Integration Testing with ngrok

### Setup ngrok

```bash
# Install ngrok
brew install ngrok  # macOS
# OR download from https://ngrok.com/download

# Start ngrok tunnel
ngrok http 5000

# Output will show:
# Forwarding https://abc123.ngrok.io -> http://localhost:5000
```

### Configure Twilio Webhook

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to: Messaging → Settings → WhatsApp sandbox settings
3. Set webhook URL: `https://abc123.ngrok.io/webhook`
4. Save

### Send Test Messages

Send WhatsApp messages to your Twilio sandbox number:
```
join <your-sandbox-code>
/summarizer help
Hello, this is a test message
/summarizer 1hr
```

## Mock Testing (No External APIs)

Create mock implementations for testing without API calls:

```python
# mock_llm.py
class MockLLMProvider:
    def summarize(self, messages):
        return f"Mock summary of {len(messages)} messages"

# Use in tests
from llm_service import LLMService
service = LLMService()
service.provider = MockLLMProvider()
```

## Performance Testing

### Message Volume Test

```python
# load_test.py
from database import Database
from datetime import datetime, timedelta
import random

db = Database()

# Insert 1000 test messages
for i in range(1000):
    db.save_message(
        message_sid=f'TEST{i}',
        from_number='whatsapp:+1234567890',
        to_number='whatsapp:+14155238886',
        body=f'Test message {i}',
        timestamp=datetime.utcnow() - timedelta(hours=random.randint(0, 24))
    )

# Test query performance
import time
start = time.time()
messages = db.get_messages_since(hours=24)
elapsed = time.time() - start
print(f"Retrieved {len(messages)} messages in {elapsed:.2f}s")
```

### LLM Response Time

```python
# test_llm_speed.py
import time
from llm_service import LLMService

service = LLMService()
messages = [{'timestamp': 'now', 'from': 'test', 'body': 'test'} for _ in range(50)]

start = time.time()
summary = service.summarize_messages(messages)
elapsed = time.time() - start
print(f"LLM took {elapsed:.2f}s for {len(messages)} messages")
```

## Common Test Scenarios

### Scenario 1: Empty Messages
```
Command: /summarizer 24hr
Expected: "No messages found in the last 24 hour(s)."
```

### Scenario 2: Invalid Hours
```
Command: /summarizer 0hr
Expected: Error message about positive numbers
```

### Scenario 3: Large Time Range
```
Command: /summarizer 200hr
Expected: Error message about maximum 168 hours
```

### Scenario 4: Help Command
```
Command: /summarizer help
Expected: Help text with commands and examples
```

### Scenario 5: Regular Message
```
Message: "Hello everyone!"
Expected: Message stored, no response sent
```

## Automated Testing (Future)

### Unit Tests

```bash
# Install pytest
pip install pytest pytest-cov

# Run tests
pytest tests/ -v --cov=.
```

### Example Test Structure

```
tests/
├── __init__.py
├── test_config.py
├── test_database.py
├── test_llm_service.py
├── test_bot_handler.py
├── test_whatsapp_client.py
└── test_main.py
```

## Troubleshooting Tests

### Issue: "Import Error"
```bash
# Make sure you're in the project directory
cd /path/to/whatsapp_bot

# Set PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)
```

### Issue: "Database locked"
```bash
# Stop the bot if running
docker-compose down

# Remove database
rm data/whatsapp_bot.db
```

### Issue: "LLM API timeout"
```bash
# Use local LLM for testing
# Or increase timeout in llm_service.py
```

## CI/CD Testing

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest tests/
```

## Best Practices

1. **Always test locally first** before deploying
2. **Use local LLMs** for development to save API costs
3. **Mock external APIs** in unit tests
4. **Test edge cases**: empty data, invalid input, API failures
5. **Monitor logs** during testing: `./logs.sh`
6. **Clean up test data** after testing
7. **Version your .env** for different environments

## Test Checklist

Before deploying to production:

- [ ] Configuration loads correctly
- [ ] Database operations work
- [ ] LLM service generates summaries
- [ ] Webhook receives messages
- [ ] Commands are parsed correctly
- [ ] Help message is sent
- [ ] Summary command works
- [ ] Daily summary triggers
- [ ] Error handling works
- [ ] Health endpoint responds
- [ ] Docker builds successfully
- [ ] Logs are readable

---

**Happy Testing! 🧪**
