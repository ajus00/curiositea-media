# Curiositea reel QA gate (reviewer agent)

The reviewer is a separate agent that did not make the reel. A reel is posted only on PASS.
Any BLOCKER = FAIL. MAJOR issues must be fixed unless the reviewer explains why they are acceptable.

## Inputs the reviewer gets
- final video (mp4), stems folder (voice_full.wav, music.wav, fx.wav), words.json (word timings of the raw narration)
- script text, the factual claims list with source URLs, the Instagram caption + sources comment

## 1. Hook (first 3 s) — viewers decide here
- Frame at 0.0 s must work as a still: a clear subject + readable caption + the surprising claim. BLOCKER if the first frame is mostly empty background or the caption is missing.
- The narrator must start speaking within 0.4 s. MAJOR if later.
- First sentence states a surprise/contradiction, not background. MAJOR if not.

## 2. Voice and pacing (the main complaint about past reels)
- Speaking rate over the whole voice track: 135–165 words per minute. BLOCKER above 175 (feels rushed), MAJOR above 165 or below 125.
- Pauses: sentence breaks should have audible gaps of about 0.25–0.7 s. MAJOR if most sentence breaks are under 0.2 s (sounds chopped) or any gap is over 1.2 s (dead air).
- No tempo processing (atempo / speed-up) applied after synthesis. BLOCKER if present.
- Voice clearly on top: during speech, music + fx at least 12 dB below voice (measure RMS of stems or of the mix with/without voice). MAJOR if less.
- Loudness of final mix: -16 to -12 LUFS integrated, true peak ≤ -1 dBTP. MAJOR otherwise.
- Transcript of the final audio matches the script (no dropped or added words). BLOCKER if a sentence is missing.
- words.json must belong to the exact raw.wav used: at every sentence start, the word onset in words.json matches an energy onset in raw.wav within 0.15 s. BLOCKER if not (a wrong take once slipped through with TTS reading "3M" as "three million"). Also listen-proxy acronyms/numbers: check their spoken duration is plausible.

## 3. Look: light, colour, legibility
- Inspect at least one frame every 2 s plus every beat change. View them, don't just compute.
- Overall exposure: not murky. Mean luma of the scene area should be roughly 55–140 (0–255). MAJOR if darker frames dominate.
- Warm, coherent palette; no clashing or garish colours; nothing looks broken (stray shapes, misplaced objects, shapes floating oddly).
- Text: every caption and label fully inside the frame, not clipped, not overlapping other text, readable on a phone (≥ 26 px at 1080 wide for small credits, captions ≥ 60 px). BLOCKER for clipped/overlapping caption text; MAJOR for clipped labels.
- Safe zones: nothing essential in the bottom 320 px (Instagram UI) or top 200 px.
- Caption sync: at 5 sample word times, the highlighted word matches the spoken word within ~0.15 s.

## 4. Story and facts
- Every factual claim is supported by a reliable source (check them yourself with web search; don't trust the provided list blindly). BLOCKER for a wrong or unsupported claim stated as fact.
- No overclaiming; folklore stated as folklore; numbers match sources.
- Length ≤ 60 s. Ends on a question or a clear payoff + sign-off.

## 5. Post copy
- Caption: keyword-rich first line, short story, question CTA, a "send this to…" line, sources-in-comments line (no AI-voice line in the caption since 17 Dec 2026; the post carries Instagram's AI label instead), max 5 hashtags. MAJOR if any missing; BLOCKER if more than 5 hashtags.
- Sources comment lists the sources actually used.

## Output format
VERDICT: PASS or FAIL
Then a table: check | result | measured value | severity | fix (specific and actionable).
Then up to 3 suggestions that would most raise watch time (optional).
