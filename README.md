# Meta Muse 2 Prompt Directors

Turn a video idea into a prompt you can paste into Meta Muse 2. These two Markdown skills help ChatGPT and Claude plan shots, direct movement and keep people and products recognizable between frames. You generate the video in your video tool.

**Tested in ChatGPT.** Claude users can use the same instructions. We have not independently tested the Claude workflow.

| Choose a skill | Best for | Download |
| --- | --- | --- |
| [Commercial Director](skills/muse-2-commercial/SKILL.md) | UGC, product demonstrations, fashion reveals, local business ads | [Commercial ZIP](https://github.com/saurabhjha05/Meta-Muse2-Skill/raw/refs/heads/main/downloads/muse-2-commercial.zip) |
| [Cinematic Director](skills/muse-2-cinematic/SKILL.md) | Short films, one-take scenes, action, visual comedy, surreal worlds | [Cinematic ZIP](https://github.com/saurabhjha05/Meta-Muse2-Skill/raw/refs/heads/main/downloads/muse-2-cinematic.zip) |

If the viewer needs to understand a product benefit, choose Commercial. If the camera move or the story is the point, choose Cinematic. Each ZIP contains one folder with one readable `SKILL.md`. Neither requires scripts, API keys or the other skill.

## Try it in any chat

1. Open a skill name above and copy the raw Markdown, or attach its `SKILL.md` to a chat.
2. Ask “Use these instructions for this conversation. Turn the following brief into one copy-ready Meta Muse 2 prompt.”
3. Add a brief from the examples below. For a reference-based shot, attach your assets and say which details each one controls.
4. Copy the resulting prompt into your video tool. Attach the same assets there and match the reference labels to its interface. Check the available duration and aspect ratio before rendering.

This route works without installing a persistent skill. In a new chat, supply the instructions again.

## Install for repeated use

Review the source above before uploading. Download the individual skill ZIP from the table, one per installation. GitHub’s **Code → Download ZIP** bundles the entire repository, including both skills and documentation.

### ChatGPT

1. Open **Plugins → Skills** in the sidebar.
2. Select **Add → Upload from your computer** and choose the individual skill package. If the picker expects a Markdown file, extract the ZIP and select the enclosed `SKILL.md`.
3. After the scan, check that the skill is available. Start a new chat and name it in your request, for example “Use muse-2-commercial for a 10-second product reel.”

If uploads are unavailable for your account or workspace, use the chat method above. See [OpenAI’s Skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

### Claude

1. Open **Customize → Skills**. Use the **+** menu to create a skill and choose the upload option.
2. Upload the individual ZIP with its named folder intact. Enable the skill.
3. Start a chat and ask “Use muse-2-cinematic to plan a continuous tracking shot.”

If your workspace restricts custom skills, use the chat method above. See [Anthropic’s Skills guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Examples

### Commercial · show how a product works

> Use muse-2-commercial. Write a 10-second vertical phone reel for a refillable tea tin. Image 1 defines the rigid green tin. Image 2 defines the silver pouch. Show the refill in daylight, no voice-over. End on the label.

A possible output excerpt

> 0–3s. Phone propped on a kitchen shelf. The open green tin sits on the left, lid flat behind it. A hand lifts the silver pouch from the right.  
> 3–7s. Tea falls in a narrow stream. The pouch folds under the fingers. The tin keeps its circular rim.  
> 7–10s. The pouch exits right. The hand seats the lid with a click and withdraws. Hold the unobstructed label.

### Cinematic · reveal a joke in one take

> Use muse-2-cinematic. Write a 12-second vertical live-action comedy. Begin tight on a passenger tapping to music. Slide across the windshield to reveal a cow driving. Keep the steering wheel and its reflection hidden until the reveal. End on one synchronized nod. No dialogue.

### Repair · fix a face or prop without rewriting the scene

> Keep the existing shot order and runtime. At 4 seconds the actor’s glasses drift during a turn. At 6 seconds the carton bends when a pouch crosses it. Rewrite only those beats. Give me one change to test first.

## What informed the skills

We studied community-created Meta Muse 2 prompts for commercial and cinematic videos, including examples creators reported had worked particularly well. We looked at how writers assign references, stage reveals, time camera moves and carry object state between shots. The [design notes](docs/prompt-analysis.md) discuss 11 examples and include tests you can run on your own footage.

> **Disclaimer**  
> We make no claim that these skills produce the best results. Recreation counts indicate activity, not measured video quality. We did not independently verify every community render or run a controlled benchmark. Output varies with the model, source material, timing and scene complexity. Facial drift, object deformation and lettering errors can still occur.

This is an independent community project with no affiliation with Meta, OpenAI or Anthropic.
