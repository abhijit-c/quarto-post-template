# Quarto Technical Post Template

A starter repository for writing and publishing a single-page technical post using Quarto (<https://quarto.org/>), Python managed by `uv` (<https://docs.astral.sh/uv/>), and automatic deployment to **GitHub Pages**.
The template comes with a short worked example—*Estimating $\pi$ with Monte Carlo*—that demonstrates good technical blogging habits and core Quarto features: definitions, theorems, proofs, LaTeX math, static and executable Python code, reusable modules in `src/`, tables, plots, callouts, and BibTeX citations.

---

## 1. Quick Start

### Step 1: Create your repository from this template
1. Click **Use this template -> Create a new repository** at the top of this GitHub page.
2. Give your repository a name (for example, `spectral-clustering-post`) and make it **Public**.

### Step 2: Enable GitHub Pages
1. In your new repository, go to **Settings -> Pages**.
2. Under **Build and deployment -> Source**, select **GitHub Actions**.

That's all the GitHub configuration required!
Every push to `main` will automatically render and publish your site to `https://<your-username>.github.io/<your-repo-name>/`.
That's because of the GitHub workflow attached to this repo, see `.github/workflows` if you're curious.

### Step 3: Set up locally
Install `uv` (<https://docs.astral.sh/uv/getting-started/installation/>) if you don't already have it, then clone your repository and sync the environment:

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
uv sync
```

`uv sync` installs Python, `quarto-cli`, Jupyter, `numpy`, `matplotlib`, and your local package in `src/` in one step.

### Step 4: Preview your post locally
Start Quarto's live-reloading preview server:

```bash
uv run quarto preview
```

This opens your post in a browser and automatically refreshes whenever you edit `index.qmd`.

---

## 2. Project Layout

```text
.
├── _quarto.yml                        # Quarto website configuration (theme, math, layout)
├── index.qmd                          # Your single-page post (Markdown + LaTeX + Python)
├── references.bib                     # BibTeX citations used in index.qmd
├── styles.css                         # Optional CSS styling tweaks
├── pyproject.toml                     # Python project metadata & dependencies
├── uv.lock                            # Pinned dependency lockfile (managed by uv)
├── src/
│   └── post/                          # Reusable Python modules imported by index.qmd
│       ├── __init__.py
│       ├── monte_carlo.py             # Example helper module (replace with yours)
│       ├── plotting.py                # Matplotlib styling matched to the page theme
│       └── fonts/                     # Bundled Source Sans 3 TTFs for Matplotlib
└── .github/
    └── workflows/
        └── publish.yml                # GitHub Actions workflow to deploy to GitHub Pages
```

---

## 3. Making It Your Own

1. **Update metadata**: Edit the `title`, `subtitle`, `author`, and `abstract` in `index.qmd`, and update `website.title` in `_quarto.yml`.
2. **Organize your code**: Put core algorithms, data structures, or numerical helpers in `src/post/` (e.g., `src/post/my_algorithm.py`) and import them cleanly from `index.qmd`:
   ```python
   from post.my_algorithm import solve
   ```
   Keeping heavy implementation code in `src/` keeps your `index.qmd` focused on exposition, experiments, and visualizations.
3. **Add Python packages**: If desired, use `uv add` so both `pyproject.toml` and `uv.lock` stay in sync:
   ```bash
   uv add scipy pandas
   ```
4. **Replace the example**: Once you've seen how the mechanics work, delete `src/post/monte_carlo.py`, update `src/post/__init__.py`, and replace the contents of `index.qmd` and `references.bib` with your own post.

---

## 4. Publishing to GitHub Pages

Every time you commit your changes and push to `main`, e.g.

```bash
git add -A
git commit -m "Add my post"
git push origin main
```

The website will build on GitHub's machines and deploy automatically.
You can watch the build progress under the **Actions** tab on GitHub.
The **Publish Quarto Site to GitHub Pages** workflow installs your exact `uv.lock` environment, executes `index.qmd`, and deploys the rendered site.
Once that turns green, you should be able to visit `https://<your-username>.github.io/<your-repo-name>/` to see your post!

### Optional: freezing slow computations
By default, GitHub Actions re-runs your Python code on every push so your post is always reproducible and up to date with changes in `src/`.
If your post has long-running simulations or requires local hardware (like a GPU), you can uncomment `execute: freeze: auto` in `_quarto.yml`, run `uv run quarto render` locally, and commit the generated `_freeze/` folder.
Keep in mind that `freeze: auto` only re-executes when `index.qmd` itself changes—if you edit files in `src/`, delete `_freeze/` or run `uv run quarto render index.qmd` to refresh outputs.

---
