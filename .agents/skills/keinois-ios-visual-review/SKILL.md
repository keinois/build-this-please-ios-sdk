---
name: keinois-ios-visual-review
description: Review substantial iOS UI and complete feature flows with native mockups and candidate builds. Skip documentation, small cosmetic fixes, and App Store screenshot production.
---

1. For design decisions, use an isolated SwiftUI mockup with synthetic fixture data and the repository’s existing components. Keep prototype-only behavior out of the shipping target.
2. Verify the actual candidate from entry through the outcome. Cover applicable back, cancel, failure and recovery paths. Use the repository’s simulator workflow; a slim visual fixture does not verify system, account or production behavior.
3. Record a short sanitized receipt with the exact commit or patch and build, environment and fixture, observed actions and outcomes, and remaining gaps. Re-review changed outcomes even when the screen looks the same.
4. Keep disposable captures and review artifacts outside Git or under the ignored `/.visual-review/` directory. Keep reusable fixtures only when useful. Clean up disposable work after merge, sign-off and final QA. This workflow does not authorize publishing or remove approval gates.
