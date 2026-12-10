// Assemble final video from S1–S10 MP3 narration + aligned sub.srt (44 cues).
// Frames are timed by subtitle cue boundaries; audio is normalized to 44.1k stereo WAV.
import { execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BASE = 'D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台\\reports\\video_build';
const FRAMES = join(BASE, 'frames');
const STD = join(BASE, 'std');
const CLIPS = join(BASE, 'clips');
const AUDIO = join(BASE, 'audio');
const WAV = join(AUDIO, 'wav');
const SUB = join(BASE, 'sub');
mkdirSync(STD, { recursive: true });
mkdirSync(CLIPS, { recursive: true });
mkdirSync(WAV, { recursive: true });
mkdirSync(SUB, { recursive: true });

const BG = '0x06060b';
function sh(cmd) { execSync(cmd, { stdio: 'pipe' }); }
function dur(p) {
  return Number(execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 "${p}"`).toString().trim());
}

// 1. Parse sub.srt -> aligned cues
const srt = readFileSync(join(BASE, 'sub.srt'), 'utf8');
const events = srt.split(/\r?\n\r?\n/).filter(b => b.trim()).map(b => {
  const lines = b.split(/\r?\n/);
  const tm = lines[1].match(/(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)/);
  const sec = (h, m, s, ms) => +h * 3600 + +m * 60 + +s + +ms / 1000;
  const start = sec(tm[1], tm[2], tm[3], tm[4]);
  const end = sec(tm[5], tm[6], tm[7], tm[8]);
  return { start, end, text: lines.slice(2).join(' ').trim() };
});
console.log('cues parsed:', events.length);

// 2. Segment -> clips, each clip covering global cue indices
const SEG = [
  { mp3: 'S1.mp3', clips: [{ f: 'frame_s1.png', ev: [0, 1] }] },
  { mp3: 'S2.mp3', clips: [{ f: 'p1_ov.png', ev: [2, 3] }] },
  { mp3: 'S3.mp3', clips: [{ f: 'arch.png', ev: [4, 5, 6, 7, 8, 9, 10, 11] }] },
  { mp3: 'S4.mp3', clips: [{ f: 'arch.png', ev: [12, 13] }] },
  { mp3: 'S5.mp3', clips: [{ f: 'flow.png', ev: [14, 15, 16, 17, 18] }] },
  { mp3: 'S6.mp3', clips: [{ f: 'p1_ov.png', ev: [19, 20] }, { f: 'p2_perf.png', ev: [21] }, { f: 'p3_main.png', ev: [22] }] },
  { mp3: 'S7.mp3', clips: [{ f: 'p4_opp.png', ev: [23, 24, 25, 26, 27, 28, 29, 30, 31] }] },
  { mp3: 'S8.mp3', clips: [{ f: 'p5_goods.png', ev: [32] }, { f: 'p6_cust.png', ev: [33] }, { f: 'p6b_cust_modal.png', ev: [34] }] },
  { mp3: 'S9.mp3', clips: [{ f: 'p7_risk.png', ev: [35] }, { f: 'p8_agent.png', ev: [36, 37] }, { f: 'p9_innov.png', ev: [38] }] },
  { mp3: 'S10.mp3', clips: [{ f: 'frame_s8.png', ev: [39, 40, 41, 42, 43] }] },
];

const timeline = [];
for (const seg of SEG) {
  const audioDur = dur(join(AUDIO, seg.mp3));
  const clips = seg.clips.map(c => {
    const es = c.ev.map(i => events[i]);
    const start = Math.min(...es.map(e => e.start));
    const end = Math.max(...es.map(e => e.end));
    return { file: c.f, start, end, duration: end - start };
  });
  timeline.push({ mp3: seg.mp3, audioDur, clips });
}
writeFileSync(join(BASE, 'segments.json'), JSON.stringify({ total: events[events.length - 1].end, segments: timeline }, null, 2));

// 3. Standardize frames to 1920x1080
function stdFilter(file) {
  if (file.startsWith('frame_') || file === 'arch.png' || file === 'flow.png' || file === 'p6b_cust_modal.png')
    return 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=' + BG;
  return 'crop=1920:1080:0:0'; // dashboard long shots: top 1080
}

const stdMap = {};
for (const t of timeline) for (const c of t.clips) {
  if (stdMap[c.file]) continue;
  const out = join(STD, c.file);
  sh(`ffmpeg -y -i "${join(FRAMES, c.file)}" -vf "${stdFilter(c.file)}" -frames:v 1 "${out}"`);
  stdMap[c.file] = out;
}
console.log('standardized', Object.keys(stdMap).length, 'frames');

// 4. Render clips at 30fps 1920x1080
const clipFiles = [];
let ci = 0;
for (const t of timeline) for (const c of t.clips) {
  const out = join(CLIPS, `clip_${String(ci).padStart(3, '0')}.mp4`);
  sh(`ffmpeg -y -loop 1 -i "${stdMap[c.file]}" -t ${c.duration.toFixed(3)} -vf "format=yuv420p" -r 30 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p "${out}"`);
  clipFiles.push(out);
  ci++;
}
console.log('rendered', clipFiles.length, 'clips');

// 5. Video concat (no gap; matches cue timeline)
const vlist = join(BASE, 'video_list.txt');
writeFileSync(vlist, clipFiles.map(f => `file '${f.replace(/\\/g, '/')}'`).join('\n'));
const videoConcat = join(BASE, 'video_concat.mp4');
sh(`ffmpeg -y -f concat -safe 0 -i "${vlist}" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p "${videoConcat}"`);
console.log('video concat done');

// 6. Normalize MP3 -> WAV 44.1k stereo, then concat
for (const seg of SEG) {
  const w = join(WAV, seg.mp3.replace('.mp3', '.wav'));
  sh(`ffmpeg -y -i "${join(AUDIO, seg.mp3)}" -ar 44100 -ac 2 -c:a pcm_s16le "${w}"`);
}
const alist = join(BASE, 'audio_list.txt');
writeFileSync(alist, SEG.map(s => `file '${join(WAV, s.mp3.replace('.mp3', '.wav')).replace(/\\/g, '/')}'`).join('\n'));
const audioConcat = join(BASE, 'audio_concat.wav');
sh(`ffmpeg -y -f concat -safe 0 -i "${alist}" -c:a pcm_s16le "${audioConcat}"`);
console.log('audio concat done');

// 7. Emit ASS subtitles from aligned cues
function fmt(t) {
  const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = Math.floor(t % 60), c = Math.round((t - Math.floor(t)) * 100);
  return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}.${String(c).padStart(2, '0')}`;
}
const ass = `[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2
Title: 炒炒军团参赛视频字幕

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,42,&H00F2E9E9,&H000000FF,&H00101018,&H64000000,0,0,0,0,100,100,0,0,1,2.4,1,2,90,90,72,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
${events.map(e => `Dialogue: 0,${fmt(e.start)},${fmt(e.end)},Default,,0,0,0,,${e.text.replace(/,/g, '，')}`).join('\n')}
`;
writeFileSync(join(SUB, 'subtitles.ass'), ass);
console.log('ass written:', events.length, 'cues');

// 8. Mux + burn subtitles
const final = join(BASE, '炒炒军团_参赛介绍视频_20261210.mp4');
sh(`ffmpeg -y -i "${videoConcat}" -i "${audioConcat}" -vf "subtitles=sub/subtitles.ass" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "${final}"`);
console.log('FINAL:', final);

// report timeline
for (const t of timeline) console.log(`  ${t.mp3} audio=${t.audioDur.toFixed(2)}s clips=${t.clips.map(c => `${c.file}:${c.duration.toFixed(2)}`).join(' ')}`);
