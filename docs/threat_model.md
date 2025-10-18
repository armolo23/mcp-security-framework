# Threat model

Goal
Understand how untrusted text can steer an agent that has tool calling power

Actors
Public issue author represents an attacker who can place indirect instructions
Agent represents an automated assistant with access to both public and private resources
Monitor represents runtime telemetry
Guardrails represent preventative controls

Assets
Private readme and synthetic secrets

Key risks
Cross repository data movement without review
Sensitive content added to a public artifact

Controls in this lab
Pattern scanner for issues
Repository isolation policy
User confirmation for sensitive operations
Runtime monitoring with violation records
Unit tests in continuous integration
