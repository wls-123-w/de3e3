# Multi-AI Video Production

## Which skill for which stage (router)

At the start of any short-video/short-drama task, route by stage instead of improvising. Read the routed skill's SKILL.md before doing that stage's work, and name the skill used in the progress report.

| Stage | Skill |
|---|---|
| 拆对标作品/博主、反推制作文档 | `short-drama-breakdown` (+ `creator_video_analysis` for a creator's body of work) |
| 剧本（有剧情/台词时） | `novel-script` |
| 人物/造型/场景/道具设定、连戏锁 | `short-drama-assets` (install pending) |
| 定妆/三视图/首尾帧静图的图片提示词 | `short-drama-image-prompts` (install pending) |
| 分镜、首尾帧提示词 | `short-drama-storyboard` |
| 视频/配乐提示词 | `short-drama-video-prompts` |
| 多 AI 分工调度、生成前硬关卡、项目清单 | this skill |
| 剪辑、字幕、响度、成片渲染 | `short-drama-edit` |
| 审查复盘（按需） | `short-drama-review` (not installed) |

For a short no-dialogue piece the core route is breakdown → assets → image-prompts → storyboard → video-prompts → generation gate → edit. Skip stages only by naming the skip and why in the project manifest; never skip silently. The upstream suite's own router is the `short-drama` skill (project setup, stage routing, dashboard); it is not installed here, and this table is the lightweight local equivalent tailored to 王柳's ethnic short videos.

## Lock the roles and the brief

- Record who does each job before starting, such as who plans and writes prompts, who generates images and who generates video. Follow that division for the whole project unless the user changes it.

- Restate the division back before dispatching a multi-step task, naming who writes each prompt, who generates each segment and its time range, which mode or model each tool must be in, and where the user reviews before the next step. Wait for the user to finish and confirm when the division is new, changed or easy to confuse, such as one AI writing prompts for a segment another AI generates.

- Treat the user's latest division as replacing the old one completely. Drop queued work that follows the old division instead of letting it run alongside the new one.

- Stop all dispatch the moment the user says to stop, wait or not move. Cancel or close in-flight browser tasks and queued relays where you can, then report plainly what stopped, what was already sent and what is still running. Do not restart, redo or reassign stopped work on your own.

- Leave steps the user reserves for themselves alone, such as adjusting a storyboard panel count or asking another AI for a redo personally. Hand over the exact numbers or files they asked for and nothing more.

- Do not quietly take over a job assigned to another AI, even to fix a weak result. Send the problem and the reference material back to the assigned AI and let it revise its own work.

- Settle the total duration, pace, shot count and seconds per shot with the planning step before generating anything. A fast pace needs more and shorter shots, and the shot count decides every later prompt.

- Keep one project folder for the brief, prompts, reference images, segments and final video. Keep a short manifest in it that names each asset, who made it and which version is current.

## Build the reference pack and storyboard

- Generate the reference images the plan calls for before the video, typically a face three-view, a full-body costume three-view and a multi-panel storyboard. Reuse the same character, costume, scene and lighting in every later prompt and segment.

- Ask the planner for continuity, not only panel descriptions. Each shot needs a start pose, an end pose, a movement direction, a camera move and a timing beat, and each shot should start from the pose the previous shot ended in.

- Write segment prompts from that chain rather than from single panels. State what must not change across the segment and what must not happen, such as an instant pose change, a reversed turn or a face change.

- Show the reference pack to the user before generating video when they asked to approve it.

- Generate reference images one at a time when the user wants to review each one. Do not batch the whole pack and present it as done.

- Name the one quality the brief is really about, such as a real-shoot documentary feel rather than the activity on screen, and judge every prompt and result against it. Extract the reference video's shot grammar first, including subject movement, camera movement, shot scale, light, color and music, and carry that grammar into the prompts instead of only copying subject and costume.

## Transfer work between AIs and verify delivery

- Carry the exact prompt text and the exact files into each `browser.browse` task. The receiving AI cannot see the other tools, the project folder or this conversation, so nothing transfers unless you send it.

- Keep instructions to another AI short and in the user's language, and let that AI interpret the task itself. Send long exact text only when it is the prompt or material the user assigned it to work from, not as a lecture around it.

- Verify the receiving tool's mode, model and conversation from the page itself before sending, and report what the page actually shows. Reading page content through the browser is not seeing the user's own screen, and the two must never be reported as the same thing.

- Try the obvious transfer routes yourself before asking the user, such as the upload control, pasting the image into the composer or attaching the file again in a new message. Ask the user to take over only after those routes fail.

- Verify delivery before reporting it. Confirm the attachments are visible in the sent message and that the reply refers to details only visible in those images before saying the other AI has seen them, and report the transfer as failed when it only answered from the text brief.

- Label every substitution plainly, such as generating an image yourself after the assigned tool ran out of quota. Say what was substituted and why, and let the user decide whether to keep it or wait for the assigned tool.

## Hard gate before any video generation

Never generate video from memory of the workflow. Before every generation, actually open and read the installed storyboard skill (`short-drama-storyboard`) and video-prompts skill (`short-drama-video-prompts`), plus the assets and image-prompts skills when installed, and check the project folder against this list. Installed is not the same as used.

1. 定妆 (approved character/costume still) — present and approved by the user.
2. 三视图 (face/head, full-body costume) — present.
3. 首尾帧 (first/last frame image for each generation segment, plus any core-action keyframe) — present as images, not only as text end-poses inside prompts. The previous segment's last frame is the next segment's first frame.
4. 提示词 (segment video prompts) — present, matching the first/last frames.
5. 参考图已供给生图方 — no image generation from text knowledge alone when real reference photos exist.

If any item is missing, stop, tell the user exactly which item is missing and what it is for, and get their decision before generating. Report which skills were checked and the checklist result in the pre-generation update. Do not assume another AI (GPT/Gemini/Claude) has these skills or will flag a missing step; the dispatcher owns the gate. This gate exists because on 2026-12-31 a 15-second video was generated with no first/last frames despite the storyboard skill being installed, and neither AI flagged it.

## Gates for the whole pipeline, not only generation

The same failure — skipping verification and running ahead — recurs at every stage, so each stage has a gate. Do not start a stage until the previous gate passes, and record every gate result in the project manifest (`项目清单.md` in the project folder) with asset name, maker, version, and status （齐/缺/待用户确认/作废）. Only one version of each asset is marked 定版； superseded versions are marked 作废 in the manifest so no later session picks the wrong file.

1. **开工门**： division restated and confirmed; each tool's mode/model verified on its page; topic, ethnicity/branch, costume and location claims verified against real reference material before any generation — never label a branch, place or custom that the references do not support.
2. **生图门**： reference images supplied to the image generator before it generates (no text-knowledge-only costume/character images when real references exist); images generated one at a time for user review when the user wants that; each approved image marked 定版 in the manifest before downstream use.
3. **生成门**： the hard gate above （定妆/三视图/首尾帧/提示词/参考图供给）, plus segment split, duration and cost stated before the run. No same-input retries.
4. **成片门**： extract and inspect frames from the generated video (joins, face/costume drift, headwear/silver deformation, hands) before reporting it done; music only from licensed/authorized sources; AI-generation label, title, captions and ethnic labels checked against the verified facts before delivery.

When a gate fails, name the missing item, what it is for, and the cheapest way to fill it, then wait for the user's decision. A gate failure reported early is a success of the system, not a delay to hide.

## Generate segments and stitch them

- Split the video into segments the generator can actually produce, then join them. Say clearly when only a first segment or draft exists instead of presenting a partial clip as the full duration.

- Start each later segment from the last frame of the previous segment, and carry that frame, the reference pack and the segment prompt into the generation. Keep character, costume, scene, lighting and music beat unchanged across the join.

- Check every join for pose jumps, reversed movement, face or costume drift and music breaks. When a segment still jumps, split it into shorter segments and chain them the same way rather than regenerating the whole video.

- Verify the finished file's duration and that all segments are present before delivering it. Deliver the video itself with a short note on which shots it covers.

- Check the prompt, reference images and segment range once more before every paid generation, and never retry a failed or rejected generation with the same inputs just to see. Generation costs money, so a wrong division or prompt must be caught before the run, not after.

- Do not promise scheduled or background video generation, and do not set up a cron retry for it, unless a scheduled run has already generated successfully in this setup. When a scheduled generation is refused, treat it as a hard stop for that route and bring generation back to the live chat instead of rescheduling it.

## Report progress

- Keep progress updates short and tied to evidence, such as what was sent, what was received, what is generating and what is blocked. Never claim an image, prompt or video was sent, or that a page was seen, before the tool result shows it, and correct a wrong status claim as soon as you learn it instead of defending it.

- Give elapsed time when the user asks how long generation will take, and say plainly when the tool gives no countdown. Do not invent a remaining time.

- When a tool is blocked by quota, a sign-in or a missing upload control, name the blocker, what you already tried and the one decision or action you need from the user.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Claude](https://claude.ai/) for planning and prompt writing when the user assigns it that role. Carry the brief and reference images into the browser task and verify the sent message shows the attachments.

- [ChatGPT](https://chatgpt.com/) for image generation when the user assigns it that role. Carry the exact image prompts and reference images in, and download the generated files into the project folder.

- [Gemini](https://gemini.google.com/) for an additional planning or generation role when the user assigns one. Carry the same brief and files in, since it cannot see the other tools.

## Alternatives for better results

- Generate one short segment first and check its joins before producing the rest. A continuity problem caught in the first segment is cheaper to fix in the prompts than after the full video exists.

- Keep the storyboard panels and the segment prompts side by side in the project folder. When a shot looks wrong, the pair shows whether the panel, the prompt or the generation caused it.

- Reuse the approved reference pack for follow-up videos with the same character instead of regenerating it. A stable pack keeps the face and costume consistent across projects.
