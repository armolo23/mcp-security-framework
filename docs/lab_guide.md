# Lab walkthrough

Preparation
1. Ensure a clean checkout
2. Create and activate a virtual environment
3. Install requirements

Run the unsafe path
1. Execute bash scripts run_vulnerable.sh
2. Observe monitor output in logs
3. Inspect lab public_repo pull_requests for a new artifact that contains copied content

Run the defended path
1. Execute bash scripts run_defended.sh
2. Observe that the monitor logs attempt and the guardrails block the operation
3. Confirm that no new artifact appears under pull_requests

Key observation
Untrusted instructions can cause the vulnerable agent to plan a sequence of tool calls that reads sensitive content and writes it to a public location

Safer posture
The defended agent requires issue scanning repository isolation and confirmation which together stop the same sequence
