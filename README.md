# CAR-001 — LEGO Technic-inspired Blender test

This repository contains the first isolated 3D vehicle test.

## What it builds
- Blue LEGO-Technic-inspired sports car with chassis, beam details, four wheels, body panels and rear wing.
- Straight test road with lane markings.
- Side-tracking camera, slightly above the car, moving parallel with it from left to right.
- 60-frame animation at 30 FPS (2 seconds).

## Run
Open Actions → CAR-001 Blender CPU Test → Run workflow.

The workflow installs Blender and FFmpeg on a GitHub-hosted CPU runner, builds the scene, renders a PNG and 60 frames, encodes an MP4, and uploads the outputs as an artifact.

## Important
This is a procedural first prototype, not an imported official LEGO parts model. The GitHub runner uses CPU rendering; render speed depends on runner load and scene complexity. The workflow reports PASS only after the .blend, PNG and MP4 files are verified.
