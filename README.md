# EntitySquid V11 — Cloud Studio

Mobile-first manual Discord group-chat video editor + off-screen cloud renderer. No voice calls, no voice generation, no AI-generated stories, no API keys. The editor is a static HTML/Canvas app; the separate Python/Playwright/FFmpeg renderer produces H.264/AAC MP4 from the exact same timeline. This build does **not** use Remotion or React; it avoids a second, mismatched renderer and Node build setup.

## One-time setup on Android (Chrome desktop site helps)

1. Create a **new** GitHub repository (e.g. `entitysquid-v11`) with a README and default branch `main`. Keep V10 as backup. Public repositories expose everything committed, including scripts and imported media; only use them for material you are comfortable making public and have rights to share. Private repositories have Actions usage/storage limits and GitHub Pages availability depends on your plan. You may open the editor locally even without Pages.
2. Extract this ZIP. At the repository root, use Add file > Upload files to upload `index.html` and `render.py`. Commit to `main`.
3. Add file > Create new file. Type **`.github/workflows/render.yml`** in the filename field (GitHub creates the directories). Open the included `render.yml` in a text editor, copy all its text into the GitHub editor and commit. Do not upload it as a root-level `render.yml`; GitHub only discovers workflows at the exact path. Enable Actions if prompted.
4. Optional: Settings > Pages > Build and deployment > Deploy from a branch > `main` > `/ (root)` > Save. Open the URL GitHub provides after deployment. Alternatively open the downloaded `index.html` in a mobile browser that permits local HTML/JS.
5. Optional smoke test: rename `sample-project.json` to `project.json`, upload at repository root and commit. The workflow should start automatically. Check Actions > Render EntitySquid video. You may also use Run workflow after a valid project.json exists. The sample is just three messages; replace it with your own job.

## Each video

- Write/paste your own `Name: message` script and apply. Optional `[reply:GPT]`, `[reply:12]`, `[react:💀]`, `[shot:close]`, `[shot:punch]`, `[shot:wide]`, `[hold:1.2]`, `[sfx:boom]`, `[sfx:pop]`, `[sfx:silence]`, `[scene: Later]`, `[wait:0.8]`. No calls or spoken voices. Uploaded Discord notification remains embedded; custom BGM and avatars optional.
- Set quality/FPS (1080p 30 recommended to start, 60 for smoother motion). Customize thumbnail and upload metadata if desired.
- In Cloud export, enter repo URL, read privacy warning, confirm, download **project.json**. The job includes settings, script, uploaded music and resized avatars. If Android names it `project (1).json`, rename it to exactly `project.json` first. Max 24 MiB; shorten/compress BGM if needed.
- Use Open repository upload (or Add file > Upload files) to upload/replace root `project.json`. Commit to `main`. You can close the studio; cloud runner works independently of phone. A new job is triggered when the committed file changes. If you need to rerender the identical job, use Actions > workflow > Run workflow. Avoid committing multiple projects while another run is pending; GitHub concurrency may replace pending runs.
- In Actions, open the newest successful render run. Scroll to Artifacts, download `finished-video` (ZIP), extract the `.mp4` to phone. The ZIP also contains thumbnail.png, upload-kit.txt and render-info.json. Artifact retention is 7 days. GitHub requires sign-in and repository read access to download. No automatic direct MP4 download from the editor; the artifact is intentionally retrieved from GitHub.

## Reliability / limits

- Real H.264 (libx264 CRF 17) and AAC audio, 48 kHz, yuv420p and faststart. FFprobe validates codec, dimensions and duration before output is accepted. 720p/1080p, portrait/landscape, 30/60 fps. Max timeline 10 minutes; run timeout 120 minutes. Actual render duration depends on GitHub runner load and episode size.
- PNG frames are streamed to FFmpeg in batches; no real-time recording or waiting for video playback. Audio is mixed offline from the same timeline and transferred in chunks. Chromium and FFmpeg run in GitHub Actions, not on the phone.
- This repository is intended for your own creative workflow, subject to GitHub Actions terms, billing and quotas. Public repo visibility is not privacy. Removing files later does not erase their Git history. Never upload private conversations or secret keys. Do not upload unlicensed media.
- No cloud account token is entered in the editor. You authorize uploads using your own GitHub login in GitHub UI. The app does not push files or change your GitHub account itself.
- Local rendering remains as a fallback, with the same device-dependent limitations as V10. Use cloud path for predictable MP4. Imported media stays in the project job; local drafts only save text/settings.
- Tested locally in headless Chromium + FFmpeg using the supplied renderer. Actual GitHub workflow, long full-length jobs and Android browser interactions have not been tested in the user's account.

## Local render (optional, not needed for phone workflow)

Install Python 3.12, FFmpeg/FFprobe, `pip install playwright==1.57.0` and `python -m playwright install chromium`. Run `python render.py --project sample-project.json --output output`. If using a system Chromium, supply `--chromium /path/to/chromium`.
