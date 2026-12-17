# 05a: UX design

**Output (`docs/05-design/ux/`):**
- `flows.md`: one user flow per story. Each flow has screens, states and navigation.
- `design-system.md`: which open-source library is adopted (from the stage 04 ADR), the project **theme** (colour, type, spacing, radius, density), and any composite components the library lacks.
- `prototype/`: a clickable HTML prototype that **uses the tokens**, one page per screen.
- `screens/`: approved screenshots, the reference for the UI review.

## Steps
1. List the screens per app from the milestone's stories. Map each to its requirement IDs and acceptance criteria.
2. **Adopt, don't build:** use the library chosen in the stage 04 ADR. Define only the theme tokens (brand colours, fonts with script support for every language, radius, density), and build composites from library parts. Check that text contrast meets AA in the theme.
3. Build the prototype screens **from the library's real components** (so the app matches by construction): realistic sample data, every state (loading, empty, error, offline where relevant), and mobile and desktop viewports as the NFRs require. Set the language and i18n string length to the longest locale.
4. Review with the user, screen by screen. Record decisions in `flows.md`. Capture the approved screenshots into `screens/<app>/<screen>@<viewport>.png`.
5. Stable `data-testid` names for the key elements, listed in `flows.md`, so e2e tests can use them later.

## Done when
Every screen in the milestone is approved with all its states, the tokens are final, and the screenshots are captured.
