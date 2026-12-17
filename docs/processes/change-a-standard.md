# Changing a standard, and review before merge

This page says how the rules in [CONSTANTS.md](../../imported/infra/CONSTANTS.md) section 6 change, and how each component's work is checked against them. Seat `architect` keeps the components in step with each other. The user decides.

## A rule changes

1. **A seat finds a problem.** A seat, or architect's review, finds that a rule is missing, wrong, or read two ways. The seat asks in its own pane, or reports to the lead.
2. **Architect asks the user.** Architect puts it to the user as one question, in its own pane. The question gives each seat's position, the options with their effort and tradeoffs, and a recommendation.
3. **The user answers,** in architect's pane.
4. **Architect writes the rule** into `infra/CONSTANTS.md` on its branch, quoting the user's words and time. It merges the branch on the lead's authorisation. No other seat edits those rules, so they never conflict.
5. **The seats apply it.** The lead relays the decision to the seats it touches. Each one merges `integration` into its branch and applies the rule.

## Review before merge

Architect reads a component's work, but never changes it. It reads it at two points:

- **The perimeter or work item, before the code:** this is the cheapest point to catch a divergence.
- **The branch, before its merge into `integration`:** architect reads the names, labels, addresses, keys and access, protection, the catalog, the conf, the scripts' shape, and what the component gives to and needs from the others.

The README's four parts and its diagrams are checked by seat `librarian` before the same merge (PA-Q39; rules.md rule 16).

What happens to the findings:

- **Each finding reaches the user.**
- **A finding between components, or a README missing a part,** holds the merge until the user answers it. The answer "backlog" releases it.
- **The seat's own code review,** on a different model, remains the review of its code.
