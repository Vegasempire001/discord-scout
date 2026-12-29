# Discord Scout
An agent on a Fly.io Sprite that helps community managers find real contributors.
It reads a Discord channel through a Sprites connector, scores help, feedback and
conversation with an AI model (OpenRouter connector), sets possible scams aside,
and answers questions about who deserves recognition. A human makes the final call.

## Run
    python3 ai_scout.py demo            # sample data
    python3 ai_scout.py CHANNEL_ID --hide
    python3 ask.py --hide

Needs Discord and OpenRouter connectors. No API keys are stored in the code.
Built for Fly.io Hack-mas 2026.

## Memory
`python3 memory.py` saves the sample messages to Pinecone (Sprites connector) and searches them by meaning.
