# API Design

## Overview

This document defines all API endpoints used by the AI Business Email Assistant.

The APIs are organized by modules.

---

# Authentication

POST /auth/login

POST /auth/logout

POST /auth/refresh

GET /auth/profile

---

# Gmail

POST /gmail/connect

POST /gmail/disconnect

GET /gmail/status

POST /gmail/sync

---

# Emails

GET /emails

GET /emails/{id}

POST /emails/reply

POST /emails/draft

DELETE /emails/{id}

---

# Customers

GET /customers

GET /customers/{id}

POST /customers

PUT /customers/{id}

DELETE /customers/{id}

---

# Knowledge Base

GET /knowledge

POST /knowledge/upload

PUT /knowledge/{id}

DELETE /knowledge/{id}

---

# AI

POST /ai/generate

POST /ai/classify

POST /ai/translate

POST /ai/summarize

---

# Dashboard

GET /dashboard

GET /analytics

GET /logs

---

# Settings

GET /settings

PUT /settings

GET /ai-rules

PUT /ai-rules