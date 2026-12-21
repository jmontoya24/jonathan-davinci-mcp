# Third-party notices

This project is MIT licensed. Copyright (c) 2026 Jonathan Montoya.

The MCP server depends on the official MCP Python SDK. Optional local AI tools call other libraries only when you install the `ai` extra. Those libraries download model weights on first use. This repository does not include those weights.

## MCP Python SDK

- Project: Model Context Protocol Python SDK
- License: MIT
- Use: stdio MCP server

## faster-whisper

- Project: SYSTRAN faster-whisper
- Code license: MIT
- Use: local transcription with word timestamps
- Model weights: OpenAI Whisper models are published under the MIT license. faster-whisper downloads them when you first transcribe.

## Demucs

- Project: Meta Demucs
- Code license: MIT
- Use: local vocal isolation
- Model weights: the Demucs maintainer has stated that the pretrained weights are not covered by the MIT license and are provided for scientific purposes. The weights are trained with datasets that carry their own terms, including MusDB. Do not treat a Demucs stem as cleared for commercial publishing until you have checked the weight license that applies to the model you downloaded.

## rembg

- Project: rembg
- Code license: MIT
- Use: local background removal for still images
- Default model in this project: `u2net`, whose published weights are Apache-2.0
- Other rembg models have separate weight licenses. `bria-rmbg` / RMBG-2.0 requires a commercial agreement with BRIA for commercial use. Some newer models also carry additional encoder licenses. This project defaults to `u2net` so the first run does not select a non-commercial model.

## Pillow and SoundFile

These are pulled in by the optional AI extra when needed by rembg or audio helpers. Check the installed package metadata for the license that applies to the version you install.

## ffmpeg

`ai_extract_audio` calls an `ffmpeg` binary if one is already installed. ffmpeg is not bundled. ffmpeg builds are commonly LGPL or GPL, depending on the build.

## DaVinci Resolve

DaVinci Resolve and its scripting API are products of Blackmagic Design. This project is not affiliated with Blackmagic Design. Resolve itself is not redistributed here.
