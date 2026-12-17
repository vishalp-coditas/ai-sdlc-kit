---
paths:
  - "codebase/apps/**/*.tsx"
  - "codebase/apps/**/*.jsx"
  - "codebase/apps/**/*.vue"
  - "codebase/apps/**/*.css"
  - "codebase/packages/ui/**"
  - "docs/05-design/ux/**"
---
# UI rules

- **Design system only:** components come from the **adopted open-source library** (wrapped in the shared UI package only where theming needs it). Colours, spacing, type and radius come from the project theme tokens. No one-off styles or magic numbers.
- **Build to the approved prototype** (`docs/05-design/ux/`). A screen with no approved UX doesn't get built (Definition of Ready).
- **Every interactive element** has an accessible name, works with the keyboard and has a visible focus state. Text contrast meets WCAG 2.1 AA. Form errors are announced and linked to their field.
- **`data-testid`** on elements that e2e tests drive. Never select by CSS class or text that will change.
- **i18n:** no hard-coded user-facing strings. Every string goes through the translation layer.
- **Responsive at the agreed viewports.** Test on low-end mobile performance budgets.
- **Every state is designed and built:** loading, empty, error, offline (where relevant), success.
- **After every UI task:** Playwright flow + snapshot + axe scan, then the `ui-reviewer` agent compares the result with the prototype.
