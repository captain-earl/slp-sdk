# ServiceLine Pro SDK

Python/JS package for all ServiceLine Pro integrations.

## Installation

```bash
# JavaScript/TypeScript
npm install @slp/sdk

# Python
pip install slp-sdk
```

## Usage

```typescript
import { SLPClient } from '@slp/sdk';

const client = new SLPClient({
  apiKey: 'your-api-key',
});

// Use Composio
await client.composio.execute('slack_post_message', {
  channel: '#general',
  text: 'Hello from SLP!'
});

// Use GHL
const contacts = await client.ghl.contacts.list();

// Use SuperMemory
await client.memory.add({
  content: 'Important context',
  tags: ['client', 'meeting']
});
```

## Integrations

- **Composio** - 100+ app integrations (Google, Slack, X, Notion, etc.)
- **GHL** - GoHighLevel CRM/Automation
- **SuperMemory** - Long-term memory storage

## Environment Variables

```bash
SLP_API_KEY=your_key
COMPOSIO_API_KEY=your_key
GHL_API_KEY=your_key
SUPERMEMORY_API_KEY=your_key
```
