# The Farmer's Secret — 3D animation project

A procedural low-poly 3D short built with Blender and rendered to MP4 by GitHub Actions. The visual target is a bright, game-like countryside with a recurring farmer character, growing trees, smooth camera moves, and a final aerial heart-forest reveal.

## What is included

- `blender/scene.py`: generates and animates the scene in Blender.
- `.github/workflows/render-farmers-secret.yml`: CPU-render workflow that packages the result as an MP4 artifact.
- `assets/voiceover.mp3`: **you need to upload your ElevenLabs voiceover here** before rendering. The workflow deliberately checks for it and stops with a clear message if missing.

## Render

1. Upload the supplied voiceover MP3 to `projects/farmers-secret-animation/assets/voiceover.mp3` on this branch.
2. Open the repository's **Actions** tab.
3. Choose **Render The Farmer's Secret** → **Run workflow**.
4. Select `preview` (720×1280) first. For the final render choose `1080p`.
5. Download the `farmers-secret-mp4` artifact from the completed workflow run.

The default animation length is 49 seconds at 30 fps. The 1080p render is CPU-intensive and may take a while on a standard GitHub-hosted runner. The preview option is provided to validate framing and timing before committing to the full render.

## Story beats

The scene is staged as one continuous 3D world, not a slideshow: establish the countryside, introduce the farmer, animate the planting/growth, build suspense around the unusual clearing, then rise into the heart-shaped forest reveal and finish on the farmer.

## Notes

- The render is silent until the voiceover is uploaded; the workflow muxes the MP3 into the final MP4.
- No generated reference images or copyrighted character assets are bundled.
- Tune scene timing, tree count, camera keyframes, and materials in `blender/scene.py`.
