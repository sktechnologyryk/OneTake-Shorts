# Reproduce the reference flight

This is the actual pilot implementation with local output paths. It illustrates the look and the frame pipeline. It will make Mail Express again if run unchanged. For a new topic, work on a fresh episode copy. Use a new script, turnarounds, performance, environment, voice, music and route.

Use a separate Python 3.11 environment with the versions in requirements.txt, FFmpeg on PATH and a desktop GPU driver supporting OpenGL 3.3. The Python Blender module runs in a new process. Run commands from Example. Each chosen output must be unused.

```text
python -m pip install -r requirements.txt
python flight.py 0.5 0 6
python director.py 1440 Master.mp4
python project.py
python ../onetake-shorts/scripts/check.py Master.mp4
```

The quick sheet is flight0.jpg. The project export is OneTake-Pilot.blend. These commands read local media only. Blender supplies the camera and editable animation. The final stylized lights, outlines, motion blur and word captions use the bundled ModernGL renderer. A viewport or F12 render will look different. The MP4 is the reference for the finished look.

## Adapt the pipeline

- edit.json records timed story beats and finalwords.json records word timings. Each group's timed word count must match its caption text. The final beat sets duration. voice.wav drives performance and mixed.wav supplies the complete soundtrack. Rebuild both for the new episode.
- parts/ contains the actual project textures. parts.json lists aspect ratios. actors.py implements the articulated character poses. depot.py builds the pilot world and the vehicle. Replace story-specific geometry and poses for the next episode.
- flight.py defines the moving target, camera waypoints and continuity. Rebuild its frame function, beat boundaries and motion windows for the new topic. Its K points are world coordinates. T and L follow moving objects. The series helper scripts/camera.py works separately on Blender Z-up data.
- movie.py supplies timing, projection, subtitles and base lighting. engine.py performs GPU shading. director.py bakes the camera and calls FFmpeg. project.py exports the editable scene with textures and sound packed.
- Keep the one-shot trajectory and native resolution. Verify continuity and close-up framing in a short preview before spending time on a master. Never treat a rerun of the pilot as a new episode.
