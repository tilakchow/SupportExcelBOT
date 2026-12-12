# ExcelBOT browser edition

The web interface runs the original Python functions inside a dedicated Pyodide worker. Workbooks stay in browser memory. The first visit downloads roughly 13 MB of assets before compression. Large workbooks may need a desktop browser. The original Streamlit app remains available from the repository root.

## Local use

Run these commands from web with Node 22 or later and Python installed.

    npm ci
    npm run build
    python -m http.server 8844 --bind 127.0.0.1 --directory dist

Open http://127.0.0.1:8844 in a browser. Opening index.html directly will prevent worker loading.

## Vercel

From web, after building, run npx vercel login and then npx vercel deploy dist --prod. For Git integration use the repository root, framework Other, install command npm ci --prefix web, build command npm run build --prefix web, and output directory web/dist. Ensure web can access the sibling core directory.

All deployed assets including Python source and bank defaults are visible to visitors. Use company access controls before sharing internally. Keep secrets out of this bundle. Test large workbooks with representative synthetic data before rollout.

The wheels in wheels/ are the unmodified PyPI distributions of openpyxl 3.1.5 and et-xmlfile 2.0.0 with their bundled licenses. The build copies these as ZIP archives for Pyodide. DM Sans is served locally with its license.
