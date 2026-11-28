# Portfolio Spacefast deployment

This directory is independent of the existing profile README and vinyl player.

- Repository: assumie/assumie
- Branch: portfolio-spacefast
- Root directory: portfolio
- Install command: npm install
- Build command: npm run build
- Output directory: dist

Connect the GitHub repository in the Spacefast dashboard and select this branch and root directory. The build generates seven static HTML pages. After the public URL is assigned, add canonical URLs, a sitemap with absolute URLs, and verify indexing. Review all portfolio claims and public contact links before publishing.

For local development: npm install, npm run build, then serve dist with a static HTTP server. Review keyboard navigation, project filters, reduced motion, viewport sizes and dependency audit. No backend or secrets are required. The 3D treatment uses CSS transforms and Framer Motion, not a WebGL scene.