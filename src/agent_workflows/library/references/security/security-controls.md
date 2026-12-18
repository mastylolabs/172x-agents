# Security Controls and Threat Checklist

Activate for Tier-3 changes touching trust boundaries, authentication/authorization, secrets, untrusted input, external egress, subprocess execution, financial/order actions, or persistent sensitive data.

## Threat & control checks

1. **Trust boundaries & auth:** Verify server/host-enforced authorization on every privileged or cross-owner path; never trust client claims or LLM prompts for policy enforcement.
2. **Secrets & redaction:** Keep credentials in environment variables or OS keychains; never persist tokens/keys in repos, fixtures, logs, error messages, or tool outputs.
3. **Untrusted input & injection:** Validate schemas, bounds, and paths at boundaries; use argument-list subprocess calls (`shell=False`); reject symlinks/path traversal on managed writes.
4. **External actions & fail-closed safety:** Keep live trading, external publishing, billing, and destructive operations disabled by default behind explicit owner authorization and exact-artifact binding.
5. **Dependencies & supply chain:** Verify license compatibility, lockfile pinning, and minimal transitive surface before admitting new packages.

## Output expectations

Map each material risk to: **Surface → Abuse/Failure Path → Concrete Control (`CTRL-*`) → Verification Check → Owner**. Separate proposed controls from verified implemented controls.
