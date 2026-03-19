# chatbot-task

This is a bot for ACME SaaS customer support team which helps the team to respond to their customer inquiries
using Gemini LLM API.

## Getting Started
To get the bot operational, put `AI_AGENT_KEY` (from [Gemini](https://aistudio.google.com/app/apikey)), `AI_AGENT_MODEL`
(also from [Gemini](https://ai.google.dev/gemini-api/docs/models)) and `AI_AGENT_PERSONA` to character of your choice;
could be **John Doe, Jack Sparrow, or anyone** in the `settings.py`.


## Launching the Bot
i) Download/clone the code from the repository

```bash
git clone https://github.com/fmanzoor/chatbot-task.git
```

ii) Create virtual environment

```bash
python -m venv .venv
```

iii) Activate the virtual environment

```bash
source .venv/bin/activate
```

iv) Install dependencies from the `requirements.txt`

```bash
pip install -r requirements.txt
```

v) Launch the bot

```bash
./manage.py runserver
```

## Give it a spin!
Launch and point your browser to `http://127.0.0.1:8000/` to see the dashboard in action or `http://127.0.0.1:8000/chat`
to chat with the bot
