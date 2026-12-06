# Session checks: environment reach and the plugin and connector catalogs

These are first-hand checks made by the coordinating session on 6 December 2026, by running commands in the cloud container and by querying the claude.ai plugin catalog and connector registry. Where another notes file in this folder disagrees with a point here, this file is the later and more direct observation.

## 1. What the cloud container can reach and has installed

### Takeaway

The cloud environment used for this repository can do the production work itself. The media tools are installed, and the package registry, Yale's image server and the main media APIs all answer directly. The APIs still need keys.

### Checked first-hand

- Installed: Node v22.23.5 and npm, ffmpeg and ffprobe, Python 3, `pdfimages`, `pdftoppm`, ImageMagick `convert`. A Chromium build and a Chromium headless shell (build 1243) are pre-installed under `/opt/pw-browsers`, with Playwright.
- `npm view remotion version` returned `4.0.548`, so the npm registry is reachable.
- `curl` to `https://api.elevenlabs.io/v1/sound-generation` (POST, no key) returned HTTP 401 from ElevenLabs' own server (`server: uvicorn`, ElevenLabs JSON body). The host is reachable; only a key is missing. The audio notes say this sandbox cannot reach `api.elevenlabs.io`. That statement repeats an older limit and is wrong as of this check.
- `curl` reached `queue.fal.run` (404 at the root path, from fal), `api.replicate.com` (200) and `api.klingai.com` (200).
- `https://collections.library.yale.edu/manifests/2002046` returned HTTP 200 with a 403 KB IIIF Presentation 3 manifest labelled "Cipher manuscript". `www.voynich.nu` and `www.remotion.dev` returned 200. `upload.wikimedia.org` returned 301.
- `generativelanguage.googleapis.com/v1beta/models` returned 403 without a key. `help.x.com` returned 403.

### Inferences

- Remotion can probably use the pre-installed Chromium headless shell through its browser-executable option, which would sidestep the open question in the programmatic-video notes about whether Remotion's own headless-shell download is allowed. Not tested.
- Keys for ElevenLabs, fal and similar services should be stored as network secrets on the cloud environment (the session can request this through a secure form), not pasted into the chat.

### Gaps

- No render was run. No API call with a key was made.

## 2. Plugins in the claude.ai catalog

### Takeaway

The claude.ai plugin catalog ("Anthropic Directory") holds a Remotion plugin and several community plugins for video work. The user was shown an install card for five of them, and the Remotion plugin became enabled in this session during the research.

### Checked first-hand

- Catalog search on 6 December 2026 returned these plugins, all in the "Anthropic Directory" marketplace:
  - **Remotion** (author: Remotion; community tier; authored version 4.0.528). Twelve skills: best-practices, captions, create, docs, interactivity, maps, markup, multimedia, render, saas, studio, upgrade.
  - **video-shotcraft** (author: Wei Yihao; community tier; version 1.0.0). One skill. Described as "cinematic product videos with Remotion using shot recipes, motion previews, reusable components, SFX, and a production-ready template". The programmatic-video notes say it is not in Anthropic's marketplaces; it is listed in this claude.ai catalog.
  - **animation-studio** (author: Afaq Rashid; community tier; version 1.1.0). One skill. Described as hand-drawn films "where every frame is drawn in code and the soundtrack is synthesized in code", output 1080p MP4 in 16:9 or 9:16. It draws its own frames, so it does not fit a film built from manuscript scans with the user's own music.
  - **watch-video** (author: Marcin Sufa; community tier). Extracts keyframes with ffmpeg and transcribes audio, so Claude can review a rendered cut or study a reference clip.
  - **image-generation** (author: Ahmed Raza; community tier). A model-agnostic prompting guide for text-to-image models.
  - **Social Media Skills** (author: Frank Heijdenrijk; community tier). 106 skills, including `x-growth`, `platform-specs-and-validation`, `hook-writer`, `scripting-and-storyboarding`, `ai-video`, `ai-music-and-sound`, `kling`, `runway`, `veo-3`, `luma`, `nano-banana`, `flux`, `ideogram`, `capcut`.
  - **VideoDB** (partner tier; skills, commands and an MCP server for clipping, subtitles and search; uses account credits) and **Video Cleanup** (speech-audio and picture clean-up for talking-head video). Neither is needed for this piece.
- The install card shown to the user listed Remotion, video-shotcraft, watch-video, image-generation and Social Media Skills.
- After the card was shown, twelve `remotion:*` skills appeared in this session's skill list (`remotion:remotion-create`, `remotion:remotion-render`, `remotion:remotion-studio`, `remotion:remotion-markup` and others). The Remotion plugin is enabled for this session.

### Gaps

- No plugin's content was read or run by the coordinating session. Quality of the community plugins is unverified.

## 3. Connectors in the claude.ai directory

### Takeaway

Four connectors relevant to this job exist in the directory and none is connected: HyperFrames by HeyGen, ElevenLabs, Firecrawl and Canva.

### Checked first-hand

- Connector registry search on 6 December 2026, all with install state "not installed":
  - **HyperFrames by HeyGen**: "Build animated slides and motion graphics with HTML". Tools: `compose`, `render_video`.
  - **ElevenLabs**: registry description "Manage your ElevenAgents voice agents in your chat". The eight sample tool names shown are all agent-management tools (`agents_create` and similar), out of 79 tools in total. Whether the connector exposes sound-effect generation was not visible from the registry listing.
  - **Firecrawl**: "Search and extract web data".
  - **Canva**: "Search, create, autofill, and export Canva designs".
  - Also listed: **Picsart Media Studio** ("Turn your clips and photos into finished videos"), **AI Producer by OpusClip**, **Riverside**, **Tella**. These edit recorded footage and do not fit a layered animation.
- The registry's "Runway" entry is runway.team, a mobile-release tool, not the Runway video model. No Kling, fal or Replicate connector appeared in the two searches run.
- The user's request named "firebase" as a research tool. No Firebase tool is relevant to web research; the coordinating session took it to mean Firecrawl, which is not connected, and ran the research through Exa.

### Gaps

- The registry search covers only part of the directory, so a connector missing from these results may still exist.
