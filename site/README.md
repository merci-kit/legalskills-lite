# legalskills-lite documentation site

Bilingual (English / Czech) static documentation and marketing site for `legalskills-lite`, built with [Merci UI](../../../merci-ui) components, React 19 and Vite.

## Develop

```bash
npm install
npm run dev        # http://127.0.0.1:5174
```

`merci-ui` is consumed from the local checkout (`file:../../../merci-ui`) because it is not published on npm. Adjust the path in `package.json` if your checkout lives elsewhere.

The public repository URL used in the install instructions is a single constant in `src/config.ts`. Update it when the GitHub repo is created.

## Build

```bash
npm run build      # tsc --noEmit && vite build
```

The build writes the static site to `../docs/`. That output is committed, so GitHub Pages can serve it without a Node toolchain.

## Publish on GitHub Pages

1. Commit `site/` and the generated `docs/`.
2. In the repository settings, open **Pages** and set **Source** to *Deploy from a branch*, branch `main`, folder `/docs`.
3. The site is served at `https://<owner>.github.io/<repo>/`.

Routing is hash-based (`#/en/install`, `#/cs/guide`) and Vite uses a relative base, so the build works from any subpath.

## Content

All copy lives in `src/content/en.ts` and `src/content/cs.ts`. The Czech file is typed against the English one, so a missing or misshapen section fails the build. Add a page in `src/pages/`, register it in `src/lib/router.ts` and `src/App.tsx`, then add its label to `nav` in both content files.

The skill version appears in the hero badge in both content files. Update it in both when the skill version changes.
