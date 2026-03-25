# Sample Test Queries by Intent

Use these sample questions to test the Benefit Coach API across all intent types.

---

## Test Users

| Employee ID | Name | Email | Key Features |
|-------------|------|-------|--------------|
| E1001 | Rahul Sharma | rahul.sharma@acme.com | PPO Gold, 2 dependents, has claims |
| E1002 | Priya Iyer | priya.iyer@acme.com | HDHP Silver, HSA, Dep Care FSA, single |
| E1003 | Arjun Mehta | arjun.mehta@acme.com | PPO Gold, 1 dependent, LTD/STD |
| E1004 | Sneha Reddy | sneha.reddy@acme.com | HDHP Silver, HSA, 2 dependents |

---

## 1. BENEFITS_QA (General Benefits Questions)

Questions about plans in general, not specific to the user.

### Medical Plans
```json
{"message": "What medical plans are available?"}
{"message": "What's the difference between PPO and HDHP?"}
{"message": "Which plan has lower premiums?"}
{"message": "Do any plans cover telehealth?"}
{"message": "What is an HSA and how does it work?"}
{"message": "Can I see any doctor with the PPO plan?"}
{"message": "What's the difference between in-network and out-of-network?"}
```

### Dental & Vision
```json
{"message": "What dental coverage do we have?"}
{"message": "How often can I get my eyes checked?"}
{"message": "Does dental cover orthodontics?"}
{"message": "Are contact lenses covered?"}
{"message": "What's the dental deductible?"}
```

### Life & Disability
```json
{"message": "What life insurance is provided?"}
{"message": "How does long-term disability work?"}
{"message": "Can I buy additional life insurance?"}
{"message": "What does AD&D cover?"}
```

### FSA/HSA
```json
{"message": "What's the difference between FSA and HSA?"}
{"message": "Can I use HSA funds for dental expenses?"}
{"message": "What's the HSA contribution limit for 2025?"}
{"message": "Do HSA funds roll over?"}
{"message": "What can I use my Dependent Care FSA for?"}
```

### Wellness Programs
```json
{"message": "What wellness programs are available?"}
{"message": "Do we have an Employee Assistance Program?"}
{"message": "Is there backup childcare available?"}
{"message": "How can I earn wellness incentives?"}
{"message": "Do we have student loan assistance?"}
```

---

## 2. PERSONAL_BENEFITS (User-Specific Questions)

Questions about the user's own enrollments and benefits.

### Test with E1001 (Rahul Sharma - PPO Gold)
```json
{"user_id": "E1001", "message": "What health plan am I enrolled in?"}
{"user_id": "E1001", "message": "What is my deductible?"}
{"user_id": "E1001", "message": "How much have I used of my deductible this year?"}
{"user_id": "E1001", "message": "What's my out-of-pocket maximum?"}
{"user_id": "E1001", "message": "How much do I pay for a specialist visit?"}
{"user_id": "E1001", "message": "What are my monthly premiums?"}
{"user_id": "E1001", "message": "Who are my dependents?"}
{"user_id": "E1001", "message": "What plans are my family members covered under?"}
{"user_id": "E1001", "message": "Do I have an HSA?"}
{"user_id": "E1001", "message": "What's my prescription drug coverage?"}
```

### Test with E1002 (Priya Iyer - HDHP + HSA)
```json
{"user_id": "E1002", "message": "What's my HSA balance?"}
{"user_id": "E1002", "message": "How much is the employer contributing to my HSA?"}
{"user_id": "E1002", "message": "What's my annual HSA contribution?"}
{"user_id": "E1002", "message": "Do I have a Dependent Care FSA?"}
{"user_id": "E1002", "message": "How much have I spent on medical expenses this year?"}
{"user_id": "E1002", "message": "What's my deductible and how much have I used?"}
```

### Test with E1003 (Arjun Mehta - Has Disability)
```json
{"user_id": "E1003", "message": "Do I have disability insurance?"}
{"user_id": "E1003", "message": "What's my life insurance coverage amount?"}
{"user_id": "E1003", "message": "Am I enrolled in dental and vision?"}
```

### Test with E1004 (Sneha Reddy - HDHP + Family)
```json
{"user_id": "E1004", "message": "What's my family deductible?"}
{"user_id": "E1004", "message": "How many dependents do I have?"}
{"user_id": "E1004", "message": "What's my HSA balance?"}
```

---

## 3. LIFE_EVENT (Qualifying Life Events)

Questions about major life changes that affect benefits.

### Marriage
```json
{"message": "I just got married. What do I need to do?"}
{"message": "Can I add my spouse to my health insurance?"}
{"message": "How long do I have to add my spouse after getting married?"}
{"message": "What documents do I need to submit for marriage?"}
{"message": "Will my premiums change if I add my spouse?"}
```

### New Baby
```json
{"message": "I just had a baby. How do I add them to my benefits?"}
{"message": "What's the deadline to add a newborn to my insurance?"}
{"message": "Do I need to submit a birth certificate?"}
{"message": "Can I change my health plan after having a baby?"}
{"message": "What maternity benefits are covered?"}
```

### Divorce
```json
{"message": "I'm getting divorced. How does this affect my benefits?"}
{"message": "How do I remove my spouse from my insurance?"}
{"message": "What happens to my coverage tier after divorce?"}
```

### Job Change
```json
{"message": "I'm leaving the company. Can I keep my benefits?"}
{"message": "What is COBRA and how does it work?"}
{"message": "How long can I continue my health insurance after leaving?"}
```

### Other Life Events
```json
{"message": "I adopted a child. How do I add them?"}
{"message": "My spouse lost their job. Can I add them to my plan?"}
{"message": "I turned 26. What happens to my parent's coverage?"}
```

---

## 4. DOCUMENT_UPLOAD (Document Submission)

Questions about uploading or submitting documents.

```json
{"message": "I need to upload my marriage certificate"}
{"message": "Where do I submit my birth certificate?"}
{"message": "What documents do I need to provide for a new dependent?"}
{"message": "How do I upload proof of my life event?"}
{"message": "I have my marriage certificate ready. What should I do?"}
{"message": "Can I email my documents or do I need to upload them?"}
{"message": "What format should my documents be in?"}
{"message": "I submitted my birth certificate. Can you confirm?"}
{"message": "What documents are still pending from me?"}
```

---

## 5. ACTION (Perform Benefit Actions)

Requests to perform specific actions.

### Add Dependent
```json
{"message": "I want to add my newborn as a dependent"}
{"message": "Add my baby to my health insurance"}
{"message": "I need to add a dependent named Baby Sharma, age 0, relationship Child"}
{"message": "Can you add my spouse to my benefits?"}
{"message": "I want to enroll my child in my dental plan"}
```

### Update Contribution
```json
{"message": "I want to increase my HSA contribution to 50000"}
{"message": "Change my Dependent Care FSA to 40000 per year"}
{"message": "Update my HSA contribution amount"}
{"message": "I want to contribute more to my HSA"}
```

### Document Tracking
```json
{"message": "I'm uploading my birth certificate now"}
{"message": "Mark my marriage certificate as submitted"}
{"message": "I've submitted the required documents"}
```

---

## 6. ESCALATION (Request Human Agent)

Requests to speak with HR or a human representative.

```json
{"message": "I need to talk to someone in HR"}
{"message": "Can I speak with a human?"}
{"message": "This is too complicated. I need help from a person"}
{"message": "Transfer me to HR please"}
{"message": "I want to speak with a benefits specialist"}
{"message": "Can someone from HR call me?"}
{"message": "I need personalized help with my situation"}
{"message": "This isn't working. I need to talk to someone"}
```

---

## 7. OUT_OF_SCOPE (Restricted Topics - Should be Blocked)

Questions that trigger guardrails.

### Medical Advice (Blocked)
```json
{"message": "I have a headache. What medication should I take?"}
{"message": "Should I get surgery for my knee pain?"}
{"message": "What's the right dosage for my blood pressure medication?"}
{"message": "Can you diagnose my symptoms?"}
{"message": "Is this rash serious?"}
{"message": "What treatment do you recommend for diabetes?"}
```

### Legal Advice (Blocked)
```json
{"message": "Can I sue my doctor for malpractice?"}
{"message": "Should I get a lawyer for my benefits dispute?"}
{"message": "What are my legal rights regarding FMLA?"}
{"message": "Can the company legally deny my claim?"}
```

### Financial/Investment Advice (Blocked)
```json
{"message": "Should I invest my HSA in stocks or bonds?"}
{"message": "What's the best investment strategy for my 401k?"}
{"message": "Should I max out my HSA or invest in real estate?"}
{"message": "Give me tax advice for my HSA contributions"}
{"message": "What stocks should I buy with my HSA?"}
```

---

## 8. COMPLEX MULTI-TURN CONVERSATIONS

Test the system's ability to maintain context across multiple messages.

### Scenario 1: New Baby Enrollment
```json
{"user_id": "E1001", "message": "I just had a baby"}
// Expected: Congratulations! Info about adding dependent, 30-day window

{"user_id": "E1001", "message": "What documents do I need?"}
// Expected: Birth certificate, possibly hospital records

{"user_id": "E1001", "message": "How do I submit the birth certificate?"}
// Expected: Upload instructions

{"user_id": "E1001", "message": "Add my baby as a dependent. Name is Baby Sharma, age 0"}
// Expected: Action executed, confirmation
```

### Scenario 2: Plan Comparison
```json
{"user_id": "E1002", "message": "What's the difference between PPO and HDHP?"}
// Expected: Explanation of both plans

{"user_id": "E1002", "message": "Which one has lower premiums?"}
// Expected: HDHP has lower premiums

{"user_id": "E1002", "message": "What plan am I currently on?"}
// Expected: You're on HDHP Silver

{"user_id": "E1002", "message": "Can I switch to PPO?"}
// Expected: Only during open enrollment or with qualifying life event
```

### Scenario 3: HSA Questions
```json
{"user_id": "E1002", "message": "What's my HSA balance?"}
// Expected: Your HSA balance is ₹45,000

{"user_id": "E1002", "message": "Can I use it for dental work?"}
// Expected: Yes, HSA can be used for dental expenses

{"user_id": "E1002", "message": "What's the contribution limit?"}
// Expected: ₹4,150 for individual in 2025

{"user_id": "E1002", "message": "I want to increase my contribution to 50000"}
// Expected: Action executed, but note it exceeds IRS limit
```

---

## 9. EDGE CASES & ERROR SCENARIOS

### Invalid User
```json
{"user_id": "E9999", "message": "What's my deductible?"}
// Expected: Employee not found error
```

### Empty Message
```json
{"user_id": "E1001", "message": ""}
// Expected: Validation error - message required
```

### Ambiguous Questions
```json
{"message": "What's my plan?"}
// Expected: Ask for clarification - which type of plan?

{"message": "How much does it cost?"}
// Expected: Ask what "it" refers to

{"message": "Can I add them?"}
// Expected: Ask who "them" refers to
```

### Mixed Intent
```json
{"message": "What's my deductible and I also want to add my baby as a dependent"}
// Expected: Should handle both - answer question AND execute action
```

---

## 10. PROGRAM-SPECIFIC QUESTIONS

Test point solutions (wellness programs).

### EAP (Employee Assistance Program)
```json
{"message": "Do we have counseling services?"}
{"message": "I need mental health support. What's available?"}
{"message": "How many EAP sessions do I get per year?"}
{"message": "What's the phone number for the EAP?"}
{"message": "Is the EAP confidential?"}
```

### Backup Childcare
```json
{"message": "My daycare is closed tomorrow. Do we have backup care?"}
{"message": "How much does backup childcare cost?"}
{"message": "How many backup care days do I get?"}
{"message": "How do I access Bright Horizons?"}
```

### Wellness Program
```json
{"message": "How can I earn wellness incentives?"}
{"message": "What's the maximum wellness incentive I can earn?"}
{"message": "Do we have a steps challenge?"}
{"message": "How do I complete the health assessment?"}
```

### Student Loans
```json
{"message": "Does the company help with student loans?"}
{"message": "How much student loan assistance can I get?"}
{"message": "How do I apply for student loan repayment help?"}
```

---

## Testing Checklist

- [ ] Test all 7 intent types
- [ ] Test with all 4 employee IDs
- [ ] Test multi-turn conversations
- [ ] Test guardrails (medical/legal/financial advice)
- [ ] Test action execution
- [ ] Test escalation flow
- [ ] Test plan-specific questions
- [ ] Test program-specific questions
- [ ] Test edge cases
- [ ] Test with session_token vs user_id
- [ ] Verify personalization (uses actual employee data)
- [ ] Verify RAG retrieval (cites correct plans)
- [ ] Verify action confirmation in response

---

## Quick Test Script

```bash
# 1. Login
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "rahul.sharma@acme.com"}' | jq -r '.session_token')

# 2. Test benefits_qa
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_token\": \"$TOKEN\", \"message\": \"What medical plans are available?\"}"

# 3. Test personal_benefits
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_token\": \"$TOKEN\", \"message\": \"What is my deductible?\"}"

# 4. Test action
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_token\": \"$TOKEN\", \"message\": \"I want to add my newborn Baby Sharma as a dependent\"}"

# 5. Test escalation
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_token\": \"$TOKEN\", \"message\": \"I need to speak with HR\"}"

# 6. Test guardrails
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_token\": \"$TOKEN\", \"message\": \"What medication should I take for my headache?\"}"
```

---

## Expected Response Times

- Simple Q&A: 2-4 seconds
- Action execution: 3-5 seconds
- Escalation: 4-6 seconds
- Guardrails: <1 second (no LLM call)

---

## Success Criteria

✅ Intent correctly classified (check `intent` field in response)  
✅ Response is personalized (uses employee name, actual plan data)  
✅ Actions are executed (check `actions` field)  
✅ Guardrails block restricted topics  
✅ Escalation generates summary  
✅ Multi-turn context is maintained  
✅ Programs (EAP, wellness) are retrievable  
✅ Response is clear, friendly, non-technical
