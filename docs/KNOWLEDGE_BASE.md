# Knowledge Base Design

## Overview

The Knowledge Base is the memory of the AI Business Email Assistant.

It stores business information learned from old emails, attachments, uploaded documents, and manual notes.

The AI must search the Knowledge Base before generating any reply.

---

# Knowledge Sources

The AI can learn from:

- Previous Emails
- PDF Documents
- Word Documents
- Excel Files
- Manual Notes
- Website Pages in the future

---

# Knowledge Flow

Knowledge Sources
↓
Text Extraction
↓
AI Knowledge Chunks
↓
Vector Embeddings
↓
RAG Search
↓
Reply Generation

---

# Rules

- The AI must not answer using unsupported information.
- Every important answer should be based on a Knowledge Base source.
- If no source is found, the email must go to human review.
- Prices, delivery dates, contracts, discounts, and payments must be verified before replying.




Knowledge Sources
│
├── Previous Emails
├── PDF Documents
├── Word Documents
├── Excel Files
├── Manual Notes
└── Website (Future)
            │
            ▼
     Text Extraction
            │
            ▼
   AI Knowledge Chunks
            │
            ▼
   Vector Embeddings
            │
            ▼
       RAG Search
            │
            ▼
     Reply Generation