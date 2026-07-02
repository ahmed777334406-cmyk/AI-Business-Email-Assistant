# Database Design

## Overview

The AI Business Email Assistant uses PostgreSQL as its primary database.

The database is designed to support multiple companies, store business knowledge, manage emails, integrate with Gmail, and keep complete records of AI decisions and user actions.

---

# Database Goals

- Support multiple companies.
- Store all emails securely.
- Store business knowledge.
- Store AI conversations.
- Track every system action.
- Support future scalability.
- Enable fast AI retrieval.

---

# Main Entities

## 1. Company

Represents a company using the system.

Stores:

- Company Name
- Business Type
- Industry
- Address
- Country
- Default Language
- Time Zone
- Created Date

---

## 2. User

Represents dashboard users.

Examples:

- Owner
- Manager
- Employee

Stores:

- Name
- Email
- Password
- Role
- Company ID
- Status

---

## 3. Gmail Account

Represents the Gmail account connected to the company.

Stores:

- Gmail Address
- OAuth Tokens
- Refresh Token
- Sync Status
- Last Sync Time

---

## 4. Customer

Represents customers communicating with the company.

Stores:

- Name
- Email
- Phone
- Company
- Preferred Language
- Notes

---

## 5. Email

Stores every incoming and outgoing email.

Stores:

- Subject
- Body
- Sender
- Receiver
- Language
- Category
- Status
- Confidence Score
- AI Reply
- Created Time

---

## 6. Attachment

Stores email attachments.

Examples:

- PDF
- Word
- Excel
- Images

Stores:

- File Name
- File Type
- File Size
- Storage Path
- Email ID

---

## 7. Knowledge Base

Stores business information learned from:

- Previous Emails
- Uploaded Documents
- Manual Notes

Examples:

- Products
- Services
- Shipping
- Payment Methods
- FAQs
- Policies

---

## 8. AI Conversation

Stores every request sent to the AI.

Stores:

- Prompt
- Response
- AI Model
- Tokens Used
- Processing Time
- Confidence Score

---

## 9. AI Settings

Stores AI configuration for each company.

Examples:

- Auto Reply Enabled
- Confidence Threshold
- Default Language
- AI Provider
- Response Tone
- Human Review Rules

---

## 10. Logs

Stores every important system event.

Examples:

- Email Received
- Reply Generated
- Reply Sent
- Draft Created
- User Approved Reply
- Error

---

# Database Relationships

Company
│
├── Users
├── Gmail Account
├── Customers
├── Emails
├── Knowledge Base
├── AI Settings
└── Logs

Customer
└── Emails

Email
├── Attachments
└── AI Conversations