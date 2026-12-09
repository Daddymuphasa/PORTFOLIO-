"""A two-minute editorial cut using only the supplied screen recordings and still."""

from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DL = Path(r'C:\Users\DADDY MUPHASA\Downloads')
SOURCES = {
    'A': DL / '2026-10-16 19-43-27.mp4',
    'B': DL / '2026-10-16 19-28-16.mp4',
    'C': DL / 'PAPAGEDON-Vision-Demo better.mp4',
}
STILL = DL / 'ChatGPT Image 16 Oct 2026, 18_37_35.png'
MUSIC = Path(r'C:\Users\DADDY MUPHASA\Music\Gravity - a2zmp3.mp3')
W, H, FPS = 1920, 1080, 30
GOLD = (212, 175, 55, 255)
LIGHT = (251, 224, 153, 255)
WHITE = (246, 247, 239, 255)
MUTED = (172, 192, 180, 255)
GREEN = (102, 220, 157, 255)
FONT = Path(r'C:\Windows\Fonts')
ASSETS = ROOT / 'graphics'
CUTS = ROOT / 'cuts'
FINAL = ROOT / 'PAPAGEDON-Vision-Hackathon-Final.mp4'


def run(args, log=None):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if log:
        Path(log).write_bytes(result.stderr)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[-6000:])
    return result.stdout


def font(size, bold=False):
    return ImageFont.truetype(str(FONT / ('arialbd.ttf' if bold else 'arial.ttf')), size)


def text(d, xy, value, size=26, color=WHITE, bold=False, anchor=None):
    d.text(xy, value, font=font(size, bold), fill=color, anchor=anchor)


def spaced(d, value, y, size=22, color=GOLD, spacing=5):
    f = font(size, True)
    widths = [d.textlength(ch, font=f) for ch in value]
    x = (W - sum(widths) - spacing * (len(value) - 1)) / 2
    for ch, cw in zip(value, widths):
        d.text((x, y), ch, font=f, fill=color)
        x += cw + spacing


def gradient(im, start=540, strength=230):
    layer = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(layer)
    for y in range(start, H):
        a = int(strength * ((y - start) / (H - start)) ** .72)
        d.line((0, y, W, y), fill=(0, 5, 6, a))
    im.alpha_composite(layer)


def top_label(im, chapter, headline, sub=None):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((240, 28, 1370, 152), radius=12, fill=(3, 13, 12, 225))
    d.line((266, 47, 329, 47), fill=GOLD, width=4)
    text(d, (347, 38), chapter, 15, GOLD, True)
    text(d, (266, 72), headline, 31, WHITE, True)
    if sub:
        text(d, (267, 115), sub, 17, MUTED)


def chapter_header(im, chapter, headline, sub):
    d = ImageDraw.Draw(im)
    d.line((80, 65, 146, 65), fill=GOLD, width=4)
    text(d, (165, 54), chapter, 17, GOLD, True)
    text(d, (80, 106), headline, 48, WHITE, True)
    text(d, (82, 174), sub, 22, MUTED)


def badge(d, x, y, value, width=230, color=GREEN):
    d.rounded_rectangle((x, y, x + width, y + 38), radius=7, fill=(4, 20, 14, 225), outline=color, width=1)
    text(d, (x + 14, y + 10), value, 15, color, True)


def logo_asset():
    # The mark is keyed from an actual frame of the supplied recording.
    frame = Image.open(ROOT / 'inspect-C-8.png').convert('RGBA')
    mark = frame.crop((45, 25, 177, 106))
    arr = np.asarray(mark).copy()
    r, g, b = [arr[:, :, i].astype(float) for i in range(3)]
    mask = (r > g * 1.03) & (g > b * 1.22) & (r > 62)
    arr[:, :, 3] = np.where(mask, np.minimum(255, np.maximum(0, (r - 40) * 3)), 0).astype(np.uint8)
    result = Image.fromarray(arr)
    result.save(ASSETS / 'logo-from-recording.png')
    return result


def stamp_logo(im, mark, box):
    x, y, w, h = box
    logo = mark.copy()
    scale = min(w / logo.width, h / logo.height)
    logo = logo.resize((round(logo.width * scale), round(logo.height * scale)), Image.Resampling.LANCZOS)
    im.alpha_composite(logo, (int(x + (w - logo.width) / 2), int(y + (h - logo.height) / 2)))


def overlay_for(s, index, mark):
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    kind = s['kind']
    if kind == 'cold':
        gradient(im, 480, 242)
        text(d, (112, 660), 'THE VISUALS COULD ONLY', 52, WHITE, True)
        text(d, (112, 729), 'HEAR THE MUSIC.', 62, GOLD, True)
        d.line((114, 835, 429, 835), fill=GOLD, width=3)
        text(d, (113, 866), 'PAPAGEDON VISION  /  HACKATHON EDITION', 19, WHITE, True)
        second = Image.new('RGBA', (W, H))
        gradient(second, 480, 242)
        sd = ImageDraw.Draw(second)
        text(sd, (112, 660), 'NOW THEY CAN', 59, WHITE, True)
        text(sd, (112, 736), 'SEE THE ROOM.', 72, GOLD, True)
        sd.line((114, 840, 429, 840), fill=GOLD, width=3)
        text(sd, (113, 871), 'SIGHT + SOUND. DIRECTED LIVE.', 19, WHITE, True)
        second.save(ASSETS / 'cold-second.png')
    elif kind in ('title', 'end'):
        d.rectangle((0, 0, W, H), fill=(0, 6, 7, 175))
        stamp_logo(im, mark, (735, 185, 450, 270))
        d = ImageDraw.Draw(im)
        spaced(d, 'HACKATHON EDITION', 493, 18, GOLD, 5)
        text(d, (W / 2, 589), 'PAPAGEDON VISION', 74, WHITE, True, 'mm')
        d.line((655, 656, 1265, 656), fill=(212, 175, 55, 160), width=2)
        if kind == 'title':
            text(d, (W / 2, 724), 'AN AGENT THAT SEES THE CROWD', 29, LIGHT, True, 'mm')
            text(d, (W / 2, 769), 'AND DIRECTS THE VISUALS.', 29, LIGHT, True, 'mm')
            text(d, (W / 2, 867), 'POWERED BY OPENCV 5 + AWS', 21, WHITE, True, 'mm')
        else:
            text(d, (W / 2, 735), 'VISION-DRIVEN IMMERSION', 31, LIGHT, True, 'mm')
            text(d, (W / 2, 817), 'papagedon.com/app', 32, WHITE, True, 'mm')
            text(d, (W / 2, 896), 'OPENCV 5 + AWS LAMBDA', 20, GOLD, True, 'mm')
    elif kind == 'panel':
        chapter_header(im, '01 / THE INTERFACE', s['headline'], s['sub'])
        d = ImageDraw.Draw(im)
        # Frames surround a full view and an editorial detail of the recorded UI.
        d.rounded_rectangle((77, 257, 1163, 872), radius=8, outline=(105, 139, 118, 200), width=2)
        fx, fy, fw, fh = s['focus_box']
        d.rounded_rectangle((fx - 4, fy - 4, fx + fw + 4, fy + fh + 4), radius=9, outline=GOLD, width=3)
        text(d, (80, 921), 'YOUR LIVE DEMONSTRATION', 17, MUTED, True)
        text(d, (s['focus_box'][0], s['focus_box'][1] - 46), s['detail_label'], 19, GOLD, True)
        if s.get('note'):
            lines = s['note'].split('|')
            for i, line in enumerate(lines):
                text(d, (s['focus_box'][0], min(930, fy + fh + 42) + i * 31), line, 18, WHITE)
        d.line((80, 1002, 1840, 1002), fill=(48, 76, 59, 220), width=1)
        text(d, (80, 1026), 'PAPAGEDON VISION', 15, GOLD, True)
        text(d, (1840, 1026), 'OPENCV 5 + AWS LAMBDA', 15, MUTED, True, 'ra')
    elif kind == 'split':
        chapter_header(im, '02 / THE CAMERA SEES THE ROOM', 'LIVE INPUT. MEASURED RESPONSE.', 'The recorded camera, readouts and visual stay on the same timeline.')
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((78, 228, 682, 682), radius=9, outline=GOLD, width=3)
        d.rounded_rectangle((78, 733, 682, 1044), radius=9, outline=(90, 156, 110, 255), width=2)
        d.rounded_rectangle((738, 228, 1844, 1054), radius=9, outline=(90, 156, 110, 255), width=2)
        badge(d, 96, 246, 'RECORDED CAMERA FEED', 248)
        text(d, (82, 702), 'MOTION / DENSITY / ROOM ENERGY', 19, GOLD, True)
        badge(d, 760, 246, 'MATCHING LIVE VISUAL', 242)
    elif kind in ('full', 'immersive'):
        if s.get('headline'):
            top_label(im, s['chapter'], s['headline'], s.get('sub'))
        if s.get('highlight'):
            x, y, w, h = s['highlight']
            d.rounded_rectangle((x, y, x + w, y + h), radius=12, outline=GOLD, width=3)
        if s.get('camera'):
            d.rounded_rectangle((1587, 67, 1863, 275), radius=9, outline=GOLD, width=2)
            badge(d, 1588, 290, 'RECORDED CAMERA', 274)
        if s.get('room'):
            d.rounded_rectangle((1487, 713, 1863, 928), radius=8, outline=(112, 180, 128, 255), width=2)
            text(d, (1490, 682), 'ROOM READ / OPENCV 5', 17, LIGHT, True)
        if kind == 'immersive':
            stamp_logo(im, mark, (1710, 946, 150, 92))
            text(d, (1785, 1047), 'PAPAGEDON', 12, LIGHT, True, 'mm')
    path = ASSETS / f'overlay-{index:02d}.png'
    im.save(path)
    return path


# All timing entries below refer to visible actions and visuals in supplied recordings.
SHOTS = [
    dict(kind='cold', source=None, at=0, start=0, end=8),
    dict(kind='title', source='B', at=44, start=8, end=15),
    dict(kind='full', source='C', at=2, start=15, end=19, chapter='01 / THE INTERFACE', headline='THE LIVE VISUAL WORLD', sub='papagedon.com/app · recorded product demonstration'),
    dict(kind='panel', source='C', at=7, start=19, end=23, headline='THE DIRECTOR', sub='Auto mode, manual override and the crowd-weight slider.', crop=(28, 809, 402, 242), fixed_detail='inspect-C-8.png', focus_box=(1260, 395, 580, 350), detail_label='AUTO / MANUAL', note='Room-aware scene selection|Crowd weight α'),
    dict(kind='panel', source='B', at=48, start=23, end=25, headline='THE SHADER LIBRARY', sub='2D, 3D, Batman and Trance families.', crop=(1400, 352, 490, 635), focus_box=(1302, 258, 520, 674), detail_label='2D / 3D / BATMAN'),
    dict(kind='panel', source='C', at=20, start=25, end=27, headline='THE SHADER LIBRARY', sub='Browse the available scenes while the world keeps moving.', crop=(1400, 148, 480, 636), focus_box=(1302, 258, 520, 689), detail_label='TRANCE / SCENE CONTROLS'),
    dict(kind='panel', source='B', at=178, start=27, end=31, headline='CAMERA ON. TRACK LOADED.', sub='Your live camera and Gravity feed the experience.', crop=(28, 775, 402, 274), focus_box=(1260, 366, 580, 395), detail_label='INPUTS / CAMERA + AUDIO', note='Camera preview enabled|Music track selected'),
    dict(kind='panel', source='B', at=182, start=31, end=35, headline='ROOM READ', sub='Motion, density, crowd, vision, audio and fused room energy.', crop=(1400, 701, 490, 350), focus_box=(1260, 342, 580, 414), detail_label='LIVE READOUTS', note='Measured values from the recording|OpenCV 5 on AWS Lambda'),
    dict(kind='split', source='B', at=178, start=35, end=45, room_crop=(1400, 703, 490, 300)),
    dict(kind='split', source='C', at=79, start=45, end=55, room_crop=(1400, 792, 480, 248)),
    dict(kind='immersive', source='C', at=19.5, start=55, end=59, chapter='03 / SHADER SHOWCASE', headline='WAVE TUNNEL', sub='2D / recorded scene', camera=True),
    dict(kind='immersive', source='A', at=124, start=59, end=64, chapter='03 / SHADER SHOWCASE', headline='ARMOR SCALES', sub='2D / recorded scene', camera=True),
    dict(kind='immersive', source='C', at=53, start=64, end=69, chapter='03 / SHADER SHOWCASE', headline='PRISM SHARDS', sub='Geometry in motion', camera=True, room=True),
    dict(kind='immersive', source='B', at=170, start=69, end=75, chapter='03 / SHADER SHOWCASE', headline='AUDIO TERRAIN 3D', sub='The music becomes a world', camera=True, room=True),
    dict(kind='immersive', source='C', at=14, start=75, end=80, chapter='03 / SHADER SHOWCASE', headline='AUTO SCENE TRANSITION', sub='LIGHT CATHEDRAL 3D → WAVE TUNNEL', camera=True, room=True),
    dict(kind='immersive', source='B', at=44, start=80, end=88, chapter='04 / IMMERSION', headline='PARTICLE GALAXY 3D', sub='A full-screen world from your recording'),
    dict(kind='immersive', source='B', at=170, start=88, end=94, chapter='04 / IMMERSION', headline='SIGHT + SOUND', sub='Camera on · music loaded', camera=True, room=True),
    dict(kind='immersive', source='C', at=14, start=94, end=100, chapter='04 / IMMERSION', headline='THE WORLD KEEPS MOVING', camera=True, room=True),
    dict(kind='full', source='C', at=80, start=100, end=107, chapter='05 / PAPAGEDON VISION', headline='THE ROOM IS PART OF THE SIGNAL', sub='Camera input + motion + density + audio', highlight=(1402, 790, 478, 263)),
    dict(kind='full', source='B', at=180, start=107, end=114, chapter='05 / PAPAGEDON VISION', headline='WATCH THE ROOM READ', sub='Actual values and scene changes from your demo', highlight=(1402, 702, 486, 349)),
    dict(kind='end', source='B', at=44, start=114, end=120),
]


def snap_boundaries():
    with wave.open(str(ROOT / 'gravity-analysis.wav')) as wav:
        sr = wav.getframerate()
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(float) / 32768
    hop = 220
    n = len(samples) // hop
    rms = np.sqrt(np.mean(samples[:n * hop].reshape(n, hop) ** 2, axis=1))
    strength = np.maximum(0, np.diff(rms, prepend=rms[0]))
    times = np.arange(n) * hop / sr
    points = sorted(set(s['start'] for s in SHOTS) | {120})
    snapped = {0: 0.0, 120: 120.0}
    for p in points:
        if p in snapped:
            continue
        eligible = np.flatnonzero(np.abs(times - p) <= .13)
        best = eligible[np.argmax(strength[eligible])]
        snapped[p] = round(float(times[best]) * FPS) / FPS
    for s in SHOTS:
        s['start'] = snapped[s['start']]
        s['end'] = snapped[s['end']]
        s['duration'] = round(s['end'] - s['start'], 6)


def encode_shot(s, index, overlay, preview=False):
    duration = s['duration']
    args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-threads', '3']
    if s['kind'] == 'cold':
        args += ['-loop', '1', '-framerate', '30', '-i', str(STILL)]
    else:
        args += ['-ss', str(s['at']), '-t', str(duration), '-i', str(SOURCES[s['source']])]
    args += ['-i', str(overlay)]
    if s.get('fixed_detail'):
        args += ['-i', str(ROOT / s['fixed_detail'])]
    graph = []
    kind = s['kind']
    if kind == 'cold':
        args += ['-i', str(ASSETS / 'cold-second.png')]
        frames = int(round(duration * FPS))
        graph += [f"[0:v]scale=2160:1216:force_original_aspect_ratio=increase,crop=2160:1216,zoompan=z='1.01+0.035*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,eq=brightness=-0.08:saturation=0.93,fade=t=in:st=0:d=0.55[base]",
                  "[base][1:v]overlay=enable='lt(t,4)'[cold1]",
                  "[cold1][2:v]overlay=enable='gte(t,4)'[out]"]
    elif kind in ('title', 'end'):
        graph += ["[0:v]fps=30,crop=1280:720:80:170,scale=1920:1080:flags=lanczos,boxblur=9:3,eq=brightness=-0.10:saturation=0.7[base]",
                  "[base][1:v]overlay=0:0[out]"]
    elif kind == 'panel':
        fx, fy, fw, fh = s['focus_box']
        cx, cy, cw, ch = s['crop']
        split = "[0:v]fps=30,split=2[bg][all]" if s.get('fixed_detail') else "[0:v]fps=30,split=3[bg][all][detail]"
        detail = '2:v' if s.get('fixed_detail') else 'detail'
        graph += [split,
                  "[bg]scale=1920:1080,boxblur=18:3,eq=brightness=-0.32:saturation=0.55[base]",
                  "[all]scale=1080:608:flags=lanczos[screen]",
                  f"[{detail}]crop={cw}:{ch}:{cx}:{cy},scale={fw}:{fh}:flags=lanczos[panel]",
                  "[base][screen]overlay=80:260[v1]",
                  f"[v1][panel]overlay={fx}:{fy}[v2]",
                  "[v2][1:v]overlay=0:0[out]"]
    elif kind == 'split':
        cx, cy, cw, ch = s['room_crop']
        graph += ["[0:v]fps=30,split=4[bg][camera][room][visual]",
                  "[bg]scale=1920:1080,boxblur=20:3,eq=brightness=-0.37:saturation=0.4[base]",
                  "[camera]crop=240:180:1660:100,scale=600:450:flags=lanczos[cam]",
                  f"[room]crop={cw}:{ch}:{cx}:{cy},scale=600:306:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad=600:306:(ow-iw)/2:(oh-ih)/2:color=0x06140d,setsar=1[readout]",
                  "[visual]crop=1030:770:360:120,scale=1100:820:flags=lanczos[world]",
                  "[base][cam]overlay=80:230[v1]",
                  "[v1][readout]overlay=80:736[v2]",
                  "[v2][world]overlay=740:230[v3]",
                  "[v3][1:v]overlay=0:0[out]"]
    elif kind == 'immersive':
        split_count = 1 + int(bool(s.get('camera'))) + int(bool(s.get('room')))
        pads = ['main'] + (['cam'] if s.get('camera') else []) + (['room'] if s.get('room') else [])
        graph += [f"[0:v]fps=30,split={split_count}" + ''.join(f'[{p}]' for p in pads),
                  "[main]crop=1280:720:80:170,scale=1980:1114:flags=lanczos,crop=1920:1080:x='30+20*sin(t*0.2)':y=17,eq=saturation=1.04:contrast=1.02[base]"]
        last = 'base'
        if s.get('camera'):
            crop = '239:178:1633:115' if s['source'] == 'A' else '240:180:1660:100'
            graph += [f"[cam]crop={crop},scale=270:202:flags=lanczos[campip]", f"[{last}][campip]overlay=1590:70[v1]"]
            last = 'v1'
        if s.get('room'):
            rcrop = '490:350:1400:701' if s['source'] == 'B' else '480:263:1400:790'
            graph += [f"[room]crop={rcrop},scale=370:208:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad=370:208:(ow-iw)/2:(oh-ih)/2:color=0x06140d,setsar=1[roompip]", f"[{last}][roompip]overlay=1490:716[v2]"]
            last = 'v2'
        graph += [f"[{last}][1:v]overlay=0:0[out]"]
    else:
        graph += ["[0:v]fps=30,scale=1920:1080:flags=lanczos,eq=saturation=1.02:contrast=1.015[base]", "[base][1:v]overlay=0:0[out]"]
    major_start = index in (1, 2, 8, 10, 15, 18, 20)
    if major_start:
        graph[-1] = graph[-1].replace('[out]', '[pre]')
        graph.append('[pre]fade=t=in:st=0:d=0.18[out]')
    if kind == 'end':
        graph[-1] = graph[-1].replace('[out]', '[preend]')
        graph.append(f'[preend]fade=t=out:st={duration - 1.1:.3f}:d=1.1[out]')
    graph[-1] = graph[-1].replace('[out]', '[beforeformat]')
    graph.append('[beforeformat]setsar=1,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]')
    args += ['-filter_complex_threads', '2', '-filter_complex', ';'.join(graph), '-map', '[out]', '-an']
    if preview:
        path = ROOT / f'preview-{index:02d}.jpg'
        args += ['-ss', str(min(1.5, duration / 2)), '-frames:v', '1', str(path)]
    else:
        path = CUTS / f'shot-{index:02d}.mp4'
        args += ['-frames:v', str(round(duration * FPS)), '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-maxrate', '5500k', '-bufsize', '11000k', '-pix_fmt', 'yuv420p', '-r', '30', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '30000', '-movflags', '+faststart', str(path)]
    run(args, ROOT / f'encode-{index:02d}.log')
    return path


def soundtrack():
    # Gravity is the only audio source. Filtering creates a gradual build to 0:50.
    path = ROOT / 'Gravity-edit.m4a'
    filt = (
        "[0:a]atrim=start=0:end=120,asetpts=PTS-STARTPTS,asplit=2[low][full];"
        "[low]lowpass=f=1800,volume='if(lt(t,44),0.75,if(lt(t,50),0.75*(50-t)/6,0))':eval=frame[l];"
        "[full]volume='if(lt(t,44),0,if(lt(t,50),(t-44)/6,1))':eval=frame[f];"
        "[l][f]amix=inputs=2:normalize=0,afade=t=in:st=0:d=0.18,afade=t=out:st=116.5:d=3.5,alimiter=limit=0.95[out]"
    )
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(MUSIC), '-filter_complex', filt, '-map', '[out]', '-t', '120', '-c:a', 'aac', '-b:a', '192k', str(path)])
    return path


def main():
    ASSETS.mkdir(exist_ok=True)
    CUTS.mkdir(exist_ok=True)
    snap_boundaries()
    mark = logo_asset()
    overlays = [overlay_for(s, i, mark) for i, s in enumerate(SHOTS)]
    (ROOT / 'edit-decision-list.json').write_text(json.dumps(SHOTS, indent=2), encoding='utf-8')
    if '--previews' in sys.argv:
        ids = [0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 13, 15, 18, 19, 20]
        sheet = Image.new('RGB', (1600, 900), (3, 8, 7))
        for j, i in enumerate(ids):
            image_path = encode_shot(SHOTS[i], i, overlays[i], True)
            im = Image.open(image_path).convert('RGB').resize((400, 225), Image.Resampling.LANCZOS)
            sheet.paste(im, ((j % 4) * 400, (j // 4) * 225))
        sheet.save(ROOT / 'editorial-preview.jpg', quality=92)
        print('Editorial preview created.', flush=True)
        return
    paths = []
    resume_from = next((int(arg.split('=', 1)[1]) for arg in sys.argv if arg.startswith('--from=')), 0)
    for i, shot in enumerate(SHOTS):
        if i < resume_from:
            existing = CUTS / f'shot-{i:02d}.mp4'
            if not existing.is_file():
                raise FileNotFoundError(existing)
            paths.append(existing)
            continue
        print(f'Encoding shot {i + 1}/{len(SHOTS)}: {shot["start"]:.2f}-{shot["end"]:.2f}s / {shot["kind"]}', flush=True)
        paths.append(encode_shot(shot, i, overlays[i]))
    concat = ROOT / 'concat.txt'
    concat.write_text('\n'.join(f"file '{p.as_posix()}'" for p in paths), encoding='utf-8')
    music = soundtrack()
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(concat), '-i', str(music), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'copy', '-t', '120', '-movflags', '+faststart', '-metadata', 'title=PAPAGEDON Vision - Hackathon Edition', str(FINAL)], ROOT / 'final-mux.log')
    print(f'COMPLETE: {FINAL}', flush=True)


if __name__ == '__main__':
    main()
