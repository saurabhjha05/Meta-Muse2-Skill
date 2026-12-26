# Muse 2 · paired render benchmark

Eight ten-second vertical cases for [the two published skills](https://github.com/saurabhjha05/Meta-Muse2-Skill/tree/3e623ec30910b860269959ed98c1ad587658d9a6). Offline Python 3.10+, standard library. A human generates and rates the video. The runner plans, validates and aggregates. No API calls, paid generations or model scores are bundled.

## Start with four renders

Open a terminal in the benchmark directory. On Windows substitute py for python if needed.

    python -B bench.py check
    python -B -m unittest -v
    python -B bench.py init pilot --cases F01 C01 --repeat 1
    python -B bench.py report pilot

The generated pilot compares **F01** (turning face with glasses) and **C01** (soft pouch crossing a box). Read the four numbered prompt files under pilot/private. Generate each once in Muse, save the original MP4 as pilot/media/V001.mp4 etc. Create the media folder if your extractor omitted it. Keep the IDs. No photos are required. The pilot uses hand-written examples to test specific directions. It cannot establish skill effectiveness.

## Test the actual skills

    python bench.py init experiment --live --seed 914
    python bench.py report experiment

This plans 8 cases × 2 arms × 3 repeats = 48 renders. For a smaller live run add --cases F01 C01 --repeat 1. Use a fresh directory per experiment. The seed controls file order only. No command submits a job.

1. The producer opens private/key.json. Each case and repeat pairs an unchanged brief with a directed prompt. For live mode, load only the corresponding bundled skill in a fresh chat with the same assistant model and settings. Give it the brief under the instruction line. Ask for one paste-ready prompt preserving all events, 10 seconds and 9:16. Never supply the scorecard. Replace the entire directed text file with its first output, removing formatting wrappers. Archive that exact text. Generate a fresh expansion for each repeat. Reject unresolved references or changed goals as a failed prompt and record why. Use the unchanged brief verbatim for its partner.
2. Record model/version, date, assistant/version, settings, exact reference IDs or hashes, reviewer and seed policy in settings.json. Use identical reference inputs and render settings within each pair. If available, match render seed within a pair and vary across repeats. Otherwise log unavailable. Use a separate run for each assistant. Changing the assistant and video model together confounds the comparison.
3. Render in numeric ID order. No cherry-picking or repairs. Record failed prompts or generation refusals as failed with a reason. Leave interruptions such as outages pending. Keep media and reference photos private.
4. Give an independent reviewer only the numbered media and review.csv. Hide private files, prompts and reports until ratings are locked. Random IDs conceal assignment but visual clues may reveal it. For a second reviewer use a separate copy and keep disagreements visible.
5. Run report again. Archive the plan, prompts, settings, raw ratings, audit hashes and report. To test the fixed sample directions instead, omit --live. Do not pool fixed and live runs. To isolate the effect of the skill from general prompt expansion, run an additional experiment using generic assistant expansions without skills in the brief arm, preserve each actual prompt and label that change in settings.

## Scorecard

| ID | Stress point |
|---|---|
| C01 | Hard box behind soft packaging |
| C02 | Six-item handoff and conservation |
| C03 | Wardrobe edit at full occlusion |
| C04 | Rigid hinge and readable final pack |
| F01 | Glasses and identity during rotation |
| F02 | Doorway tracking and prop ownership |
| F03 | Concealed driver and seating geometry |
| F04 | Frozen pose, moving camera and release |

Watch once at normal speed with sound muted. Then step through the inspect_at interval, including frames immediately before and after. With optional recent FFmpeg on PATH, extract frames for an interval in seconds, for example

    python bench.py frames experiment --window V001 3 5

PNG numbering starts at 1 within the extraction. Use original timestamps for logging. Alternatively use a player with frame stepping. Confirm duration, portrait orientation and playability manually. File checks only verify presence, nonempty bytes and duplicate hashes. They cannot verify visual content.

Edit review.csv as UTF-8 CSV. Keep IDs and criteria unchanged. Set status to rated and enter 1 for pass or 0 for fail in all four columns.

- **story** — all requested events in order, portrait 9:16, duration 10 seconds within one frame. A cut in a requested one-take fails.
- **first**, **second** — apply the adjacent check1 and check2 literally. If the model avoids an event, its check fails. One clearly malformed frame fails even if invisible at playback speed. Ordinary perspective and motion blur alone are acceptable.
- **framing** — opening subject legible, decisive action and contact visible, final pose or product readable. A requested concealment is allowed.
- Any zero requires first_bad_seconds (decimal seconds from clip start), bad_frames (count distinct affected frames) and notes describing the defect. For a missing event mark the missed beat, or the last frame if it never occurs. Use failed with notes and empty scores for no output. Use pending for unreviewed clips.

A clip passes only on four ones. A completed pair contributes one win, tie or loss from the directed side. Both-pass and both-fail are ties, so read pass counts alongside wins. Pending pairs never enter totals. Review raw failures before making claims. Three repeats are a smoke test, not a population estimate. No improvement is assumed.

## Maintainer checks

Unit tests use temporary byte fixtures for file accounting only. They test neither decoding nor visual quality. The runner reads the repository skills directly. When updating the skills, record its commit and rerun both arms under matching conditions. Compare the earliest failure, affected frames and failure types before changing one instruction at a time. Avoid publishing private media or prompts.
