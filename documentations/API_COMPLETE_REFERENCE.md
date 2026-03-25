# Benefit Coach API - Complete Endpoint Reference

**Base URL:** `http://localhost:8000`

**API Documentation:** http://localhost:8000/docs (Swagger UI)

---

## Table of Contents
1. [Authentication](#authentication)
2. [Chat](#chat)
3. [Actions](#actions)
4. [Employee](#employee)
5. [Plans & Programs](#plans--programs)
6. [Feedback](#feedback)
7. [Documents](#documents)
8. [Health](#health)

---

## Authentication

### POST /auth/login
Login with email (no password required for POC).

**Request:**
```json
{
  "email": "rahul.sharma@acme.com"
}
```

**Response (200 OK):**
```json
{
  "user_id": "E1001",
  "name": "Rahul Sharma",
  "email": "rahul.sharma@acme.com",
  "session_token": "tok_a1b2c3d4e5f6"
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Employee not found"
}
```

**Test Users:**
- `rahul.sharma@acme.com` → E1001
- `priya.iyer@acme.com` → E1002
- `arjun.mehta@acme.com` → E1003
- `sneha.reddy@acme.com` → E1004

---

### GET /auth/validate/{token}
Validate a session token.

**Request:**
```
GET /auth/validate/tok_a1b2c3d4e5f6
```

**Response (200 OK):**
```json
{
  "user_id": "E1001",
  "valid": true
}
```

**Error (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired token"
}
```

---

### POST /auth/logout
Logout and invalidate token.

**Query Parameter:** `token` (string)

**Request:**
```
POST /auth/logout?token=tok_a1b2c3d4e5f6
```

**Response (200 OK):**
```json
{
  "status": "logged out"
}
```

---

## Chat

### POST /chat
Main conversational endpoint for benefits questions. Handles all intents including automatic action execution.

**Request (with session_token - recommended):**
```json
{
  "session_token": "tok_a1b2c3d4e5f6",
  "message": "What is my deductible this year?"
}
```

**Request (with user_id - for testing):**
```json
{
  "user_id": "E1001",
  "message": "What is my deductible this year?",
  "session_id": "E1001-abc12345"
}
```

**Response (200 OK - benefits_qa intent):**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "intent": "personal_benefits",
  "response": "Based on your PPO Gold plan, your individual deductible is ₹1,000 and your family deductible is ₹2,000. So far this year, you've used ₹500 of your individual deductible, so you have ₹500 remaining.",
  "actions": null,
  "escalated": false,
  "escalation_summary": null
}
```

**Response (200 OK - action intent with execution):**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "intent": "action",
  "response": "I can help you add your newborn as a dependent. I'll need the baby's full name and date of birth to complete this.\n\n✅ Action completed: add_dependent",
  "actions": {
    "action_taken": "add_dependent",
    "status": "success",
    "details": {
      "dependent_name": "Baby Sharma"
    }
  },
  "escalated": false,
  "escalation_summary": null
}
```

**Response (200 OK - escalation intent):**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "intent": "escalation",
  "response": "I've flagged your conversation for an HR representative who will follow up shortly. Here's a quick summary of what we discussed:\n\nEmployee Rahul Sharma was asking about changing their medical plan mid-year due to a qualifying life event (new baby). We discussed the 30-day enrollment window and the required documentation. The employee wants to switch from PPO Gold to HDHP Silver to take advantage of HSA benefits.",
  "actions": null,
  "escalated": true,
  "escalation_summary": "Employee Rahul Sharma was asking about changing their medical plan mid-year due to a qualifying life event (new baby). We discussed the 30-day enrollment window and the required documentation. The employee wants to switch from PPO Gold to HDHP Silver to take advantage of HSA benefits."
}
```

**Response (200 OK - out_of_scope with guardrails):**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "intent": "out_of_scope",
  "response": "I'm not able to give medical advice. For health-related questions, please consult your doctor or call the 24/7 nurse line on the back of your insurance card.",
  "actions": null,
  "escalated": false,
  "escalation_summary": null
}
```

**Intent Types:**
- `benefits_qa` - General benefits questions
- `personal_benefits` - User-specific benefits questions
- `life_event` - Marriage, baby, divorce, etc.
- `document_upload` - Document submission
- `action` - Perform an action (auto-executed)
- `escalation` - Request human agent
- `out_of_scope` - Medical/legal/financial advice (blocked)

**Error (400 Bad Request):**
```json
{
  "detail": "Either user_id or session_token must be provided"
}
```

**Error (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired session token"
}
```

---

## Actions

### POST /action
Direct action execution endpoint (optional - actions can also be performed via /chat).

**Use cases:**
- Frontend forms with structured data
- Batch operations
- Testing/debugging

---

#### Action: add_dependent

**Request:**
```json
{
  "user_id": "E1001",
  "action": "add_dependent",
  "payload": {
    "name": "Baby Sharma",
    "relationship": "Child",
    "age": 0
  }
}
```

**Response (200 OK):**
```json
{
  "action_taken": "add_dependent",
  "status": "success",
  "details": {
    "dependent_name": "Baby Sharma"
  }
}
```

**Error (400 Bad Request):**
```json
{
  "action_taken": "add_dependent",
  "status": "error",
  "details": {
    "error": "Missing fields: name, relationship"
  }
}
```

---

#### Action: upload_document

**Request:**
```json
{
  "user_id": "E1001",
  "action": "upload_document",
  "payload": {
    "document_name": "Birth Certificate"
  }
}
```

**Response (200 OK):**
```json
{
  "action_taken": "upload_document",
  "status": "success",
  "details": {
    "document": "Birth Certificate",
    "tracked": true
  }
}
```

---

#### Action: update_contribution

**Request:**
```json
{
  "user_id": "E1002",
  "action": "update_contribution",
  "payload": {
    "account_type": "HSA",
    "amount": 50000
  }
}
```

**Response (200 OK):**
```json
{
  "action_taken": "update_contribution",
  "status": "success",
  "details": {
    "account_type": "HSA",
    "new_amount": 50000
  }
}
```

**Error (404 Not Found):**
```json
{
  "action_taken": "update_contribution",
  "status": "error",
  "details": {
    "error": "Account not found"
  }
}
```

---

## Employee

### GET /employee/{employee_id}
Get complete employee profile with enrollments, dependents, accounts, claims, and documents.

**Request:**
```
GET /employee/E1001
```

**Response (200 OK):**
```json
{
  "employee": {
    "employee_id": "E1001",
    "name": "Rahul Sharma",
    "email": "rahul.sharma@acme.com",
    "age": 35,
    "department": "Engineering",
    "location": "Chennai",
    "salary": 1800000,
    "marital_status": "Married",
    "hire_date": "2020-06-15"
  },
  "enrollments": [
    {
      "plan_id": "MED-PPO-GOLD",
      "coverage_tier": "family",
      "status": "active",
      "annual_contribution": null,
      "coverage_multiplier": null
    },
    {
      "plan_id": "DEN-PPO-STANDARD",
      "coverage_tier": "family",
      "status": "active",
      "annual_contribution": null,
      "coverage_multiplier": null
    },
    {
      "plan_id": "VIS-STANDARD",
      "coverage_tier": "family",
      "status": "active",
      "annual_contribution": null,
      "coverage_multiplier": null
    },
    {
      "plan_id": "LIFE-BASIC",
      "coverage_tier": null,
      "status": "active",
      "annual_contribution": null,
      "coverage_multiplier": 2
    }
  ],
  "dependents": [
    {
      "name": "Anita Sharma",
      "relationship": "Spouse",
      "age": 33
    },
    {
      "name": "Riya Sharma",
      "relationship": "Child",
      "age": 3
    }
  ],
  "accounts": [],
  "claims": [
    {
      "employee_id": "E1001",
      "plan_id": "MED-PPO-GOLD",
      "deductible_used": 500,
      "out_of_pocket_used": 1200
    }
  ],
  "documents": {
    "employee_id": "E1001",
    "submitted_documents": [
      "Marriage Certificate",
      "Child Birth Certificate"
    ],
    "pending_documents": []
  }
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Employee E9999 not found"
}
```

---

## Plans & Programs

### GET /plans
List all benefit plans (insurance products).

**Request:**
```
GET /plans
```

**Response (200 OK):**
```json
[
  {
    "plan_id": "MED-PPO-GOLD",
    "plan_type": "PPO",
    "plan_name": "AptiaOne PPO Gold Plan",
    "carrier": "BlueCross BlueShield of Texas",
    "carrier_phone": "1-800-521-2227",
    "carrier_website": "www.bcbstx.com",
    "plan_year_start": "2025-01-01",
    "plan_year_end": "2025-12-31",
    "hsa_eligible": false,
    "network_name": "Blue Advantage",
    "summary": "The PPO Gold Plan offers predictable costs with lower deductibles and copays...",
    "coverage_tiers": {
      "employee_only": {
        "premium_employee": 210.00,
        "premium_employer": 620.00,
        "premium_total": 830.00
      },
      "family": {
        "premium_employee": 498.75,
        "premium_employer": 900.00,
        "premium_total": 1398.75
      }
    },
    "cost_sharing": {
      "in_network": {
        "deductible_individual": 1000,
        "deductible_family": 2000,
        "out_of_pocket_max_individual": 4000,
        "out_of_pocket_max_family": 8000,
        "coinsurance": 0.20
      }
    }
  },
  {
    "plan_id": "MED-HDHP-SILVER",
    "plan_type": "HDHP",
    "plan_name": "AptiaOne HDHP Silver Plan",
    "carrier": "Aetna",
    "hsa_eligible": true,
    "summary": "The HDHP Silver Plan has lower premiums and pairs with a Health Savings Account..."
  }
]
```

---

### GET /plans/{plan_id}
Get details of a specific plan.

**Request:**
```
GET /plans/MED-PPO-GOLD
```

**Response (200 OK):**
```json
{
  "plan_id": "MED-PPO-GOLD",
  "plan_type": "PPO",
  "plan_name": "AptiaOne PPO Gold Plan",
  "carrier": "BlueCross BlueShield of Texas",
  "carrier_phone": "1-800-521-2227",
  "carrier_website": "www.bcbstx.com",
  "plan_year_start": "2025-01-01",
  "plan_year_end": "2025-12-31",
  "hsa_eligible": false,
  "network_name": "Blue Advantage",
  "summary": "The PPO Gold Plan offers predictable costs with lower deductibles and copays. Ideal for employees who use medical services frequently or prefer the flexibility of seeing any doctor without a referral.",
  "coverage_tiers": {
    "employee_only": {
      "premium_employee": 210.00,
      "premium_employer": 620.00,
      "premium_total": 830.00
    },
    "employee_spouse": {
      "premium_employee": 285.50,
      "premium_employer": 620.00,
      "premium_total": 905.50
    },
    "employee_children": {
      "premium_employee": 258.00,
      "premium_employer": 620.00,
      "premium_total": 878.00
    },
    "family": {
      "premium_employee": 498.75,
      "premium_employer": 900.00,
      "premium_total": 1398.75
    }
  },
  "cost_sharing": {
    "in_network": {
      "deductible_individual": 1000,
      "deductible_family": 2000,
      "out_of_pocket_max_individual": 4000,
      "out_of_pocket_max_family": 8000,
      "coinsurance": 0.20,
      "coinsurance_note": "Plan pays 80% after deductible is met"
    },
    "out_of_network": {
      "deductible_individual": 2000,
      "deductible_family": 4000,
      "out_of_pocket_max_individual": 8000,
      "out_of_pocket_max_family": 16000,
      "coinsurance": 0.40,
      "coinsurance_note": "Plan pays 60% after out-of-network deductible is met",
      "balance_billing_applies": true
    }
  },
  "services": {
    "preventive_care": {
      "in_network": "Covered 100%, no cost sharing",
      "out_of_network": "Not covered"
    },
    "primary_care_visit": {
      "in_network": "$25 copay per visit",
      "out_of_network": "40% coinsurance after deductible"
    },
    "specialist_visit": {
      "in_network": "$50 copay per visit",
      "out_of_network": "40% coinsurance after deductible",
      "referral_required": false
    },
    "prescription_drugs": {
      "pharmacy_network": "Express Scripts",
      "tier1_generic": {
        "retail_30_day": "$10",
        "mail_90_day": "$25"
      },
      "tier2_preferred_brand": {
        "retail_30_day": "$35",
        "mail_90_day": "$87.50"
      }
    }
  },
  "exclusions": [
    "Cosmetic surgery unless medically necessary",
    "Experimental or investigational treatments",
    "Dental care (covered under separate dental plan)",
    "Vision care (covered under separate vision plan)"
  ],
  "special_features": [
    "No referral required to see a specialist",
    "Access to Blue Advantage national network",
    "Free 24/7 nurse line",
    "BCBS app with ID card, claims, and provider search"
  ]
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Plan INVALID-PLAN not found"
}
```

---

### GET /plans/programs/all
List all point solution programs (EAP, wellness, childcare, etc.).

**Request:**
```
GET /plans/programs/all
```

**Response (200 OK):**
```json
[
  {
    "program_id": "PS-EAP",
    "name": "Employee Assistance Program (EAP)",
    "provider": "Lyra Health",
    "description": "Confidential mental health and wellness support. Free short-term counseling, work-life resources, and digital wellness tools.",
    "sessions_covered_per_year": 8,
    "cost_to_employee": "Free",
    "access": "Call 1-877-LYRA-000 or visit care.lyrahealth.com",
    "covered_services": [
      "Short-term counseling (up to 8 sessions/year)",
      "Financial counseling",
      "Legal referral services",
      "Work-life balance coaching",
      "Digital mental health tools"
    ]
  },
  {
    "program_id": "PS-CHILDCARE",
    "name": "Backup Child and Elder Care",
    "provider": "Bright Horizons",
    "description": "Emergency backup care for children and adults when regular care arrangements fall through.",
    "subsidized_days_per_year": 10,
    "cost_to_employee_per_day": 25,
    "access": "www.brighthorizons.com/acmecorp or 1-877-BH-CARES",
    "covered_services": [
      "In-home backup child care",
      "In-center backup child care",
      "In-home backup elder care",
      "School holiday programs"
    ]
  },
  {
    "program_id": "PS-WELLNESS",
    "name": "Wellness Incentive Program",
    "provider": "Virgin Pulse",
    "description": "Earn up to $400/year in wellness incentive dollars by completing healthy activities.",
    "max_annual_incentive": 400,
    "activities": [
      "Complete health assessment ($50)",
      "Biometric screening ($75)",
      "Steps challenge ($0.10 per 1,000 steps, max $100)"
    ]
  }
]
```

---

### GET /plans/programs/{program_id}
Get details of a specific point solution program.

**Request:**
```
GET /plans/programs/PS-EAP
```

**Response (200 OK):**
```json
{
  "program_id": "PS-EAP",
  "name": "Employee Assistance Program (EAP)",
  "provider": "Lyra Health",
  "description": "Confidential mental health and wellness support. Free short-term counseling, work-life resources, and digital wellness tools.",
  "sessions_covered_per_year": 8,
  "cost_to_employee": "Free",
  "access": "Call 1-877-LYRA-000 or visit care.lyrahealth.com",
  "covered_services": [
    "Short-term counseling (up to 8 sessions/year)",
    "Financial counseling",
    "Legal referral services",
    "Work-life balance coaching",
    "Digital mental health tools"
  ]
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Program PS-INVALID not found"
}
```

---

## Feedback

### POST /feedback
Submit user feedback (thumbs up/down) on a chat response.

**Request:**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "query": "What is my deductible?",
  "response": "Based on your PPO Gold plan, your individual deductible is ₹1,000...",
  "rating": "up",
  "comment": "Very helpful and clear explanation!"
}
```

**Response (200 OK):**
```json
{
  "session_id": "E1001-abc12345",
  "user_id": "E1001",
  "query": "What is my deductible?",
  "response": "Based on your PPO Gold plan, your individual deductible is ₹1,000...",
  "rating": "up",
  "comment": "Very helpful and clear explanation!",
  "timestamp": "2025-03-25T10:30:45.123456+00:00"
}
```

**Rating values:** `"up"` or `"down"`

---

### GET /feedback
Get all feedback records (admin endpoint).

**Request:**
```
GET /feedback
```

**Response (200 OK):**
```json
[
  {
    "session_id": "E1001-abc12345",
    "user_id": "E1001",
    "query": "What is my deductible?",
    "response": "Based on your PPO Gold plan...",
    "rating": "up",
    "comment": "Very helpful!",
    "timestamp": "2025-03-25T10:30:45.123456+00:00"
  },
  {
    "session_id": "E1002-def67890",
    "user_id": "E1002",
    "query": "How do I add a dependent?",
    "response": "To add a dependent...",
    "rating": "down",
    "comment": "Instructions were unclear",
    "timestamp": "2025-03-25T11:15:22.987654+00:00"
  }
]
```

---

## Documents

### POST /documents/upload
Upload a document for an employee (PDF, DOCX, etc.).

**Request (multipart/form-data):**
```
POST /documents/upload
Content-Type: multipart/form-data

employee_id: E1001
document_name: Birth Certificate
file: [binary file data]
```

**Response (200 OK):**
```json
{
  "status": "success",
  "document_name": "Birth Certificate",
  "employee_id": "E1001",
  "extracted_chars": 1234,
  "preview": "STATE OF TEXAS\nCERTIFICATE OF BIRTH\n\nThis certifies that Baby Sharma was born on January 15, 2025..."
}
```

**Error (404 Not Found):**
```json
{
  "detail": "Employee not found"
}
```

---

### GET /documents/{employee_id}
Get document tracking status for an employee.

**Request:**
```
GET /documents/E1001
```

**Response (200 OK):**
```json
{
  "employee_id": "E1001",
  "submitted_documents": [
    "Marriage Certificate",
    "Child Birth Certificate"
  ],
  "pending_documents": []
}
```

**Error (404 Not Found):**
```json
{
  "detail": "No document records found"
}
```

---

## Health

### GET /health
Health check endpoint to verify API is running.

**Request:**
```
GET /health
```

**Response (200 OK):**
```json
{
  "status": "ok"
}
```

---

## Quick Start Examples

### Example 1: Complete Chat Flow

```bash
# 1. Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "rahul.sharma@acme.com"}'

# Response: {"user_id": "E1001", "session_token": "tok_abc123", ...}

# 2. Ask a question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "tok_abc123",
    "message": "What health plans do I have?"
  }'

# 3. Submit feedback
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "E1001-abc12345",
    "user_id": "E1001",
    "query": "What health plans do I have?",
    "response": "You are enrolled in...",
    "rating": "up"
  }'
```

---

### Example 2: Get Employee Info

```bash
# Get complete employee profile
curl http://localhost:8000/employee/E1001

# Get all plans
curl http://localhost:8000/plans

# Get specific plan
curl http://localhost:8000/plans/MED-PPO-GOLD

# Get all programs
curl http://localhost:8000/plans/programs/all

# Get specific program
curl http://localhost:8000/plans/programs/PS-EAP
```

---

### Example 3: Perform Action

```bash
# Add dependent via direct API
curl -X POST http://localhost:8000/action \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "E1001",
    "action": "add_dependent",
    "payload": {
      "name": "Baby Sharma",
      "relationship": "Child",
      "age": 0
    }
  }'

# OR add dependent via chat (conversational)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "E1001",
    "message": "I want to add my newborn baby as a dependent. Name is Baby Sharma."
  }'
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid/expired token |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

---

## Rate Limits

**POC:** No rate limits implemented

**Production TODO:**
- 100 requests/minute per user
- 1000 requests/hour per user
- Implement token bucket algorithm

---

## Notes

- All timestamps are in ISO 8601 format (UTC)
- Currency amounts are in Indian Rupees (₹)
- Session tokens expire on server restart (in-memory storage)
- File uploads support: PDF, DOCX, TXT, PNG, JPG
- Maximum file upload size: 10MB
