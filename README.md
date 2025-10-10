# Smart Task Planner — AI Chatbot Goal

This project demonstrates an AI-powered planner that converts a natural language goal into an actionable timeline with dependencies. The example goal used is "Develop and Deploy an AI Chatbot in 7 Days".

## Features
- FastAPI backend that requests a JSON plan from an LLM
- Streamlit frontend to input goals and view plans
- Robust prompt that forces JSON-only outputs

## Quick start (local)
1. Clone the repo
2. Set your OpenAI API key in environment variable:
   ```bash
   export OPENAI_API_KEY="sk-..."
   # on Windows PowerShell: $env:OPENAI_API_KEY = "sk-..."# smart-task-planner-chatbot
“AI-based Smart Task Planner that breaks a goal into actionable tasks using OpenAI”
