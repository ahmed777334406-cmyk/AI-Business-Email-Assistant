# System Architecture

## Overview

This document explains how the AI Business Email Assistant system is structured and how all parts communicate with each other.

# System Components

The system consists of the following main components:

- Frontend (Next.js)
- Backend (FastAPI)
- Gmail API
- AI Provider
- PostgreSQL Database
- Knowledge Base
- Email Processing Engine
- Authentication System

                    Customer
                        │
                        ▼
               Business Gmail
                        │
                        ▼
                 Gmail API
                        │
                        ▼
                  FastAPI Backend
                        │
     ┌──────────────────┼────────────────────┐
     │                  │                    │
     ▼                  ▼                    ▼
 AI Provider      PostgreSQL         File Storage
(OpenAI/Qwen)         │              (PDF, Word)
     │                │                    │
     └────────────┬───┴────────────────────┘
                  ▼
          Business Knowledge Base
                  │
                  ▼
         Email Processing Engine
                  │
                  ▼
         AI Reply Decision Engine
                  │
        ┌─────────┴──────────┐
        ▼                    ▼
 Auto Reply         Human Approval
        │                    │
        └─────────┬──────────┘
                  ▼
              Gmail API
                  ▼
              Customer