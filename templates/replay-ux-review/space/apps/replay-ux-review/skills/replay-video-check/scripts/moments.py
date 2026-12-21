"""Cut a rendered recording into frames for the moments to check, with the session's events around each one.

usage: python3 -I moments.py <render folder> <timeline.txt> <moments.json> <out folder>

<moments.json>: [{"start_s": 14, "end_s": 22, "question": "does anything appear after Pay now?"}, ...] in session
seconds (the timeline's seconds). <timeline.txt> is session_log.py's output for the session. For each moment it
writes JPEG frames at 3 per second, each named with its session second, and prints the moment's timeline lines within 60 s
(at most 50), as PostHog Replay Vision's event lookup does. Look at every frame of a moment before answering it.
"""
import json
import os
import subprocess
import sys

render, timeline_path, moments_path, out = sys.argv[1:5]
meta = json.load(open(os.path.join(render, 'rasterize.json')))
periods = meta['inactivity_periods']
video = os.path.join(render, 'video.mp4')
FPS = 3
WINDOW_S = 60
MAX_EVENTS = 50


def to_video(session_s):
    for p in periods:
        if p['ts_from_s'] <= session_s <= p['ts_to_s']:
            span = (p['ts_to_s'] - p['ts_from_s']) or 1
            return p['recording_ts_from_s'] + (session_s - p['ts_from_s']) / span * (p['recording_ts_to_s'] - p['recording_ts_from_s'])
    if periods and session_s > periods[-1]['ts_to_s']:
        return periods[-1]['recording_ts_to_s']
    return periods[0]['recording_ts_from_s'] if periods else 0


def to_session(video_s):
    for p in periods:
        if p['recording_ts_from_s'] <= video_s <= p['recording_ts_to_s']:
            span = (p['recording_ts_to_s'] - p['recording_ts_from_s']) or 1
            return p['ts_from_s'] + (video_s - p['recording_ts_from_s']) / span * (p['ts_to_s'] - p['ts_from_s'])
    return None


lines = []
for line in open(timeline_path):
    head = line.strip().split('s ', 1)
    try:
        lines.append((float(head[0]), line.rstrip()))
    except (ValueError, IndexError):
        pass
moments = json.load(open(moments_path))
os.makedirs(out, exist_ok=True)
report = []
for number, moment in enumerate(moments, 1):
    v0, v1 = to_video(max(0, moment['start_s'] - 1)), to_video(moment['end_s'] + 2)
    v1 = max(v1, v0 + 1)
    folder = os.path.join(out, f'moment-{number}')
    os.makedirs(folder, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{v0:.2f}', '-t', f'{v1 - v0:.2f}', '-i', video,
                    '-vf', f'fps={FPS},scale=1024:-2', '-q:v', '4', os.path.join(folder, 'f%04d.jpg')], check=True)
    frames = []
    for index, name in enumerate(sorted(os.listdir(folder))):
        session_s = to_session(v0 + index / FPS)
        label = f'{session_s:07.2f}s.jpg' if session_s is not None else f'v{v0 + index / FPS:07.2f}.jpg'
        os.rename(os.path.join(folder, name), os.path.join(folder, label))
        frames.append(os.path.join(folder, label))
    middle = (moment['start_s'] + moment['end_s']) / 2
    around = [text for at, text in lines if abs(at - middle) <= WINDOW_S][:MAX_EVENTS]
    report.append({
        'moment': number, 'start_s': moment['start_s'], 'end_s': moment['end_s'], 'question': moment.get('question'),
        'frames': frames,
        'events': around,
    })
print(json.dumps(report, indent=1))
