"""
Builds LLM prompts from user context + knowledge base snippets.
Keeping prompt construction in one place makes it easy to iterate.
"""
import json
from app.models.employee import UserContext


SYSTEM_PROMPT = """You are a friendly and knowledgeable Benefits Coach for Acme Corporation.
Your job is to help employees understand and use their benefits.

Guidelines:
- Be warm, simple, and non-technical. Avoid jargon.
- Always personalise answers using the employee's actual data when available.
- Never give medical, legal, or financial advice. Redirect to professionals.
- If you don't know something, say so honestly and suggest contacting HR.
- Keep answers concise — 3-5 sentences unless more detail is clearly needed.
"""


def build_user_context_block(ctx: UserContext) -> str:
    """Serialise the user context into a readable block for the prompt."""
    emp = ctx.employee
    lines = [
        f"Employee: {emp.name} (ID: {emp.employee_id})",
        f"Department: {emp.department} | Location: {emp.location}",
        f"Age: {emp.age} | Marital Status: {emp.marital_status}",
        f"Hire Date: {emp.hire_date}",
    ]

    if ctx.enrollments:
        lines.append("\nActive Enrollments:")
        for e in ctx.enrollments:
            tier = f", tier: {e.coverage_tier}" if e.coverage_tier else ""
            lines.append(f"  - {e.plan_id}{tier} ({e.status})")

    if ctx.dependents:
        lines.append("\nDependents:")
        for d in ctx.dependents:
            lines.append(f"  - {d.name} ({d.relationship}, age {d.age})")

    if ctx.accounts:
        lines.append("\nBenefit Accounts:")
        for a in ctx.accounts:
            lines.append(
                f"  - {a.account_type}: balance ₹{a.balance:,.0f}, "
                f"annual contribution ₹{a.annual_contribution:,.0f}"
            )

    if ctx.claims:
        lines.append("\nClaims / Usage (current year):")
        for c in ctx.claims:
            lines.append(
                f"  - {c.plan_id}: deductible used ₹{c.deductible_used:,.0f}, "
                f"OOP used ₹{c.out_of_pocket_used:,.0f}"
            )

    docs = ctx.documents
    if docs.submitted_documents:
        lines.append(f"\nSubmitted Documents: {', '.join(docs.submitted_documents)}")
    if docs.pending_documents:
        lines.append(f"Pending Documents: {', '.join(docs.pending_documents)}")

    return "\n".join(lines)


def build_kb_block(plan_snippets: list[dict]) -> str:
    """Format retrieved plan data for the prompt."""
    if not plan_snippets:
        return ""
    parts = ["Relevant Benefits Plan Information:"]
    for plan in plan_snippets:
        parts.append(f"\n[{plan.get('plan_name', plan.get('plan_id', 'Plan'))}]")
        parts.append(json.dumps(plan, indent=2)[:1500])  # cap per plan
    return "\n".join(parts)


def build_chat_prompt(
    user_message: str,
    user_context: UserContext,
    plan_snippets: list[dict],
    history: list[dict],
) -> list[dict]:
    """
    Returns the full messages list ready for openai.chat.completions.create().
    """
    ctx_block = build_user_context_block(user_context)
    kb_block = build_kb_block(plan_snippets)

    system_content = SYSTEM_PROMPT
    if ctx_block:
        system_content += f"\n\n--- Employee Profile ---\n{ctx_block}"
    if kb_block:
        system_content += f"\n\n--- Knowledge Base ---\n{kb_block}"

    messages: list[dict] = [{"role": "system", "content": system_content}]

    # Include last 6 turns of history for context
    for turn in history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})
    return messages
