"""
Seed internal documents that simulate a real company's knowledge base.
These are loaded into the vector store on first startup so the app
is immediately usable without any uploads.
"""

SEED_DOCUMENTS = [
    {
        "doc_id":   "doc_policy_001",
        "filename": "expense_policy.txt",
        "title":    "Employee Expense Reimbursement Policy",
        "category": "policy",
        "content":  """
EMPLOYEE EXPENSE REIMBURSEMENT POLICY
Version 3.2 | Effective April 2025

1. OVERVIEW
All employees may submit expense claims for legitimate business expenses incurred
in the performance of their duties. Claims must be submitted within 30 days of
the expense date. Late submissions require manager approval.

2. APPROVED EXPENSE CATEGORIES
- Travel: Flights (economy class for domestic, business class for flights over 8 hours)
- Accommodation: Up to ¥25,000 per night in Tokyo/Osaka, ¥18,000 elsewhere
- Meals: Up to ¥3,000 per meal for solo dining, ¥5,000 per person for client entertainment
- Transportation: Taxis permitted when public transit is unavailable after 10pm
- Software/SaaS: Pre-approval required for subscriptions above ¥5,000/month
- Conference fees: Pre-approval required above ¥50,000

3. SUBMISSION PROCESS
Step 1: Collect all receipts (electronic receipts accepted)
Step 2: Submit via the internal expense portal (expenses.internal)
Step 3: Manager approval required within 5 business days
Step 4: Finance team processes approved claims every Friday
Step 5: Reimbursement issued via payroll within 2 pay cycles

4. NON-REIMBURSABLE EXPENSES
- Personal entertainment (movies, sports events without client)
- Alcohol above ¥2,000 per person
- Traffic fines or parking violations
- Expenses without receipts above ¥1,000
- Gym memberships or personal subscriptions

5. INTERNATIONAL TRAVEL
All international travel requires pre-approval from department head and HR.
Submit travel request at least 10 business days in advance.
Per diem rates follow the Ministry of Finance standard table.

6. DISPUTES
Contact hr-expenses@company.internal within 14 days of reimbursement.
""",
    },
    {
        "doc_id":   "doc_onboard_001",
        "filename": "new_employee_guide.txt",
        "title":    "New Employee Onboarding Guide",
        "category": "onboarding",
        "content":  """
NEW EMPLOYEE ONBOARDING GUIDE
Welcome to the team! This guide covers your first 30 days.

WEEK 1: SETUP & ORIENTATION
Day 1:
- HR orientation at 9:00am, Room 3F-A
- Receive laptop and access credentials from IT (it-helpdesk@company.internal)
- Setup: Slack, Google Workspace, GitHub org access, VPN
- Meet your onboarding buddy (assigned by HR)

Day 2-3:
- Complete mandatory compliance training (links sent via email)
- Read the Engineering Handbook (Notion: /engineering/handbook)
- Setup local development environment (see devenv-setup.md in GitHub)

Day 4-5:
- Shadow your team lead for daily standups
- Get read access to main repositories
- Complete security awareness training (required within first week)

WEEK 2-3: RAMP UP
- Join your first sprint planning
- Complete your first assigned task (scope intentionally small)
- 1:1 with your manager every Tuesday 10:00am
- Attend all-hands meeting (every other Thursday 5:00pm)

MONTH 1 CHECKLIST
[ ] IT setup complete (laptop, accounts, VPN)
[ ] Slack joined: #general #engineering #your-team
[ ] GitHub access granted
[ ] Compliance training completed
[ ] Security training completed
[ ] Met with manager for 30-day check-in
[ ] Added to payroll (confirm with HR by day 5)

KEY CONTACTS
- HR: hr@company.internal / Slack: @hr-team
- IT Helpdesk: it-helpdesk@company.internal / ext. 1100
- Payroll: payroll@company.internal
- Facilities: facilities@company.internal

TOOLS WE USE
- Communication: Slack, Google Meet
- Project management: Notion, GitHub Projects
- Code: GitHub, VS Code, Docker
- Documentation: Notion, Confluence
- Cloud: GCP (request access via IT ticket)
""",
    },
    {
        "doc_id":   "doc_process_001",
        "filename": "deployment_process.txt",
        "title":    "Production Deployment Process",
        "category": "process",
        "content":  """
PRODUCTION DEPLOYMENT PROCESS
Engineering Operations — v2.1

OVERVIEW
All production deployments follow this process to ensure stability and auditability.
Emergency hotfixes follow the expedited process (Section 6).

1. PRE-DEPLOYMENT CHECKLIST
- [ ] All tests passing in CI (GitHub Actions green)
- [ ] Code review approved by at least 2 engineers
- [ ] QA sign-off on staging environment
- [ ] Release notes written in CHANGELOG.md
- [ ] Rollback plan documented
- [ ] On-call engineer notified

2. DEPLOYMENT WINDOWS
Standard window: Tuesday and Thursday, 2:00pm - 4:00pm JST
Avoid: Monday mornings, Friday afternoons, national holidays
Database migrations: Require 48-hour advance notice to DBA team

3. DEPLOYMENT STEPS
Step 1: Create release branch from main (release/YYYY-MM-DD)
Step 2: Run full test suite: `make test-all`
Step 3: Build Docker image: `make docker-build VERSION=x.y.z`
Step 4: Deploy to staging: `make deploy-staging`
Step 5: Smoke test staging (15-minute window)
Step 6: Get final approval from tech lead in #deployments Slack channel
Step 7: Deploy to production: `make deploy-prod`
Step 8: Monitor dashboards for 30 minutes post-deploy
Step 9: Post deployment summary in #deployments

4. ROLLBACK PROCEDURE
If error rate exceeds 1% or latency spikes above 2x baseline:
- Immediate: `make rollback-prod` (reverts to previous image)
- Notify #incidents channel
- File incident report within 24 hours

5. MONITORING
- GCP Cloud Monitoring dashboard: monitoring.internal
- Alerts: PagerDuty (on-call rotation) + #alerts Slack
- Logs: GCP Cloud Logging, retention 30 days

6. EMERGENCY HOTFIX PROCESS
- Get verbal approval from CTO or VP Engineering
- Skip standard window, deploy any time
- Post-deployment review required within 48 hours
- File hotfix report in incident tracker
""",
    },
    {
        "doc_id":   "doc_policy_002",
        "filename": "remote_work_policy.txt",
        "title":    "Remote Work & Hybrid Policy",
        "category": "policy",
        "content":  """
REMOTE WORK AND HYBRID POLICY
Effective January 2025

1. HYBRID WORK SCHEDULE
Standard expectation: 3 days in-office per week (Tuesday, Wednesday, Thursday)
Remote days: Monday and Friday (default)
Full remote: Available by request, requires manager approval and VP sign-off

2. HOME OFFICE REQUIREMENTS
Employees working remotely must have:
- Stable internet connection (minimum 50 Mbps download)
- Dedicated workspace free from distractions during meetings
- Company-issued laptop (no personal device for work data)
- VPN connected at all times when accessing internal systems

3. HOME OFFICE STIPEND
One-time setup allowance: ¥50,000 (new hires only, within first 6 months)
Monthly internet subsidy: ¥3,000 (added to payroll)
Submit receipts via standard expense process

4. MEETING EXPECTATIONS
- Camera on for all-hands and team meetings (exceptions for personal situations)
- Core hours: 10:00am - 4:00pm JST (must be reachable)
- Async outside core hours is acceptable; respond within 4 hours

5. INTERNATIONAL REMOTE WORK
Working from outside Japan requires pre-approval from HR and Legal.
Maximum: 30 days per year.
Tax implications are the employee's responsibility.

6. EQUIPMENT AND SECURITY
- Never leave laptop unattended in public spaces
- Enable full-disk encryption (pre-configured on company laptops)
- Use company VPN for all internal systems
- Report lost/stolen equipment to IT immediately: it-helpdesk@company.internal
""",
    },
    {
        "doc_id":   "doc_process_002",
        "filename": "code_review_guidelines.txt",
        "title":    "Code Review Guidelines",
        "category": "process",
        "content":  """
CODE REVIEW GUIDELINES
Engineering Culture Document

WHY WE DO CODE REVIEW
Code review is our primary quality gate and knowledge-sharing mechanism.
A good review improves the code AND the reviewer's understanding.

REVIEWER RESPONSIBILITIES
1. Respond to review requests within 1 business day
2. Approve OR request changes — never leave a PR in limbo
3. Be specific: point to the exact line, explain the concern
4. Distinguish blocking issues from suggestions (use [blocking] / [nit] prefixes)
5. Approve when good enough — perfect is the enemy of shipped

AUTHOR RESPONSIBILITIES
1. PR size: aim for under 400 lines changed (split large features)
2. Write a clear PR description: what, why, how to test
3. Self-review before requesting others
4. Respond to all comments before merging
5. Don't merge without 2 approvals (1 for hotfixes)

WHAT TO LOOK FOR
- Correctness: Does it do what it claims?
- Tests: Are edge cases covered?
- Security: Any injection risks, exposed secrets, insecure endpoints?
- Performance: Any N+1 queries, missing indexes, blocking calls?
- Readability: Would a new team member understand this in 6 months?
- Consistency: Follows our style guide and patterns?

WHAT NOT TO DO
- Don't nitpick formatting (that's what linters are for)
- Don't block on personal style preferences
- Don't ask for changes you wouldn't implement yourself
- Don't approve code you don't understand

MERGE CRITERIA
- CI passing (all tests green)
- 2 approvals (1 from tech lead for significant changes)
- No unresolved blocking comments
- Branch up-to-date with main
""",
    },
]


def get_all_seed_docs():
    return SEED_DOCUMENTS


def get_seed_doc(doc_id: str):
    return next((d for d in SEED_DOCUMENTS if d["doc_id"] == doc_id), None)
