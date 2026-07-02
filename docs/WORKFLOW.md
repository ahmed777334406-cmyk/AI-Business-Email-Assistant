# Email Processing Workflow

## Incoming Email Workflow

1. Customer sends an email.

2. The email arrives in the company's Gmail inbox.

3. Gmail API detects the new email.

4. The Backend retrieves the email.

5. The email is stored in the database.

6. The AI detects the email language.

7. The AI classifies the email type.

8. The Backend searches the Business Knowledge Base.

9. The AI generates a professional reply.

10. The system calculates a confidence score.

11. If confidence is high:
   - Send the reply automatically.

12. If confidence is low:
   - Save the reply as a draft.
   - Notify the user for review.

13. Save all actions in the database.