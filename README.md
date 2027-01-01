# STHALDISHA

**Explainable Multi-Hazard Relocation Decision Support**

Team: Innovexa
Challenge: Seva First Innovation Challenge, Maharashtra

## Project Status

Fresh project. Features are proposed until implemented and tested.

## Pilot Selection

- Primary district: Raigad (not yet locked)
- Backup district: Sangli (not yet locked)
- Pilot cluster: Pending data availability assessment

## Principles

- Missing data does not mean low hazard or safety.
- Preserve original datasets.
- Document source, date, CRS, resolution, licence and limitations.
- Do not claim a feature works until tested.
- Government and community experts retain decision authority.

## Publish the dashboard on GitHub Pages

1. Push this project to a GitHub repository with `main` as the default branch.
2. In the repository, open **Settings → Pages** and select **GitHub Actions** as the source.
3. Open **Actions → Publish dashboard to GitHub Pages** and run the workflow, or push a commit to `main`.
4. The deployment job displays the live URL when it finishes. The usual address is `https://OWNER.github.io/REPOSITORY/`.

The Pages build generates static evidence snapshots from the backend. Refresh on the published dashboard reloads the deployed snapshot. Run the workflow again to publish updated evidence. The Python API can still run locally with `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` after installing `requirements.txt`.
