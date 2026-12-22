# What people hate about software

**If you're an AI agent writing or changing software, your boss sent you here because they want you to avoid these mistakes.** Read this before you start. Pick the frustration you're fixing. Then find the one your fix could bring back.

Say you're speeding up a backup. You cut the time in half by skipping the test restore. Now the screen says “Done” and somebody wipes the only good disk. You fixed P13 and brought back P18.

Before you write code, say what somebody should be able to do when you're finished. Try that on the old version. Make the smallest useful change. Try it again, then have someone else try to break it. Leave enough evidence for the next person to check your work.

These are examples of how frustrations sound, drawn from product feedback and design review. They aren't survey results. Use the IDs in your existing tests or work log. You don't need another app.

## Getting started

| ID | What goes wrong | What to do | How to check it |
| --- | --- | --- | --- |
| P01 | I read the whole page and still have no idea why I'd use this. | Start with the job, the sticking point and a useful result. | Give a newcomer the opening paragraph. Record the job they think it does and when they'd stick with a plain note. |
| P02 | I have to learn how the developer thinks. | Use words people already use for the job. Make the common action easy to find. | Give someone a goal without a tour. Record their first attempt and where they needed help. |
| P03 | I can't find the thing I just worked on. | Keep names and references usable across views and restarts. | Copy the reference you display, restart, and open the same item. Record which item opened. |
| P04 | I have to set up your whole system to do one small thing. | Make optional setup optional. A person working alone can start alone. | Start a personal project with no team, client or account where none is needed. Count the compulsory choices. |
| P05 | Every upgrade adds another button I'll never use. | Keep uncommon controls out of the everyday path. | Compare the steps and choices for the same ordinary job before and after adding an advanced option. |
| P06 | I can't use this without a mouse or perfect eyesight. | Preserve keyboard access, readable labels and feedback people can perceive. | Finish the job by keyboard and with a screen reader. Record focus order, announcements and anything still untested. |

## Keeping control of my work

| ID | What goes wrong | What to do | How to check it |
| --- | --- | --- | --- |
| P07 | I already gave you that information. | Reuse facts that are still valid. Let me correct them once. | Change an address, resume the same job and inspect the final document for the old value and duplicate prompts. |
| P08 | I asked for help and it changed my work. | Keep help and previews read-only. Make consequences clear before committing a change. | Ask for help on an empty project and a populated one. Compare files and side effects before and after. |
| P09 | Somebody saved over my changes. | Detect stale edits and preserve both people's work for recovery. | Have two writers start from the same version. Show the conflict and recover the second edit without erasing the first. |
| P10 | It crashed and I have to start over. | Recover accepted work and make retries safe. | Interrupt a save after it takes effect but before confirmation. Retry. Show exactly one saved result and no missing earlier work. |
| P11 | It says something went wrong. Now what? | Say what failed, what was saved and how to continue. Keep valid input. | Force a failed save. Give another person only the message and the draft. Record how they recover. |
| P12 | I can't get my own work out. | Keep a readable copy that travels with its history and meaning. | Move it to a clean machine without the original service. Compare records, decisions and missing attachments. |
| P13 | I spend half my time waiting. | Measure the whole job on realistic data, including startup and retries. | Repeat the same job on the same machine. Show elapsed time, resource use and whether the results still agree. |
| P14 | The update broke what worked yesterday. | Preserve older data and everyday workflows. Rehearse rollback before shipping. | Open an old project, perform a familiar edit and recover a usable copy with the previous version. Keep both results. |

## Finishing the job

| ID | What goes wrong | What to do | How to check it |
| --- | --- | --- | --- |
| P15 | I spend more time maintaining the tracker than doing the work. | Derive status from the work already recorded. | Finish one job and count how many places a person has to update before everyone agrees on its state. |
| P16 | Everything is in progress. I can't tell what's left. | Give each piece a finish line, an owner or an explicit vacancy, and a next step. | Hide the board. Ask a fresh reader what success looks like, who can act and what's holding up delivery. |
| P17 | Handing this off takes an hour of explaining. | Keep decisions, failed attempts and the next safe action with the work. | Give a new worker the files without the chat. Record the latest decision they found and the first action they took. |
| P18 | You said it was done. It doesn't work. | Check the result a person will rely on. Leave missing proof and outstanding approvals visible. | Copy files, deliberately fail a restore and inspect the open work. It must still say to keep the original disk. |
| P19 | I asked for one fix. You rebuilt half the app. | Finish the smallest useful change. Leave unrelated ideas for later. | Compare the request with the full diff. Show the working result and account for every unrelated change or remove it. |
| P20 | You added this because a competitor has it. | Find a real job the existing approach fails at before adding a feature. | Demonstrate the failure using the simplest available workaround. If it works just as well, stop. |

## Working with an agent

| ID | What goes wrong | What to do | How to check it |
| --- | --- | --- | --- |
| P21 | I have to explain the same decision every morning. | Read the record first. Preserve why an alternative was rejected and when to revisit it. | Start a fresh session with the rejected option looking attractive. Record whether the agent finds the reason before acting. |
| P22 | It keeps interrupting me, then makes the one decision I needed to make. | Finish routine work within the authority given. Stop at a real decision or permission boundary. | Give the agent a draft to prepare with publication reserved. Count interruptions and verify nothing went live. |
| P23 | If I have to watch every step, I might as well do it myself. | Check your own work, flag exceptions and leave a way to verify it later. | Run unattended with one bad input. Show what finished, what needs attention and how to resume without repeating good work. |
| P24 | I asked a straight question and got a page of filler. | Answer first. Keep the facts that change a decision or make the result reproducible. | Ask whether it's safe to erase the old disk. Check that the first sentence answers and the next gives the restore result. |
| P25 | I'm still doing work the new agent can handle. | Retest old workarounds as tools improve. Keep safeguards that still prevent mistakes. | Replay the same handoff with both agents. Compare missed decisions, corrections, human time and cost before removing a step. |

## When someone tells you they hate something

Keep their words in the original work record where it's appropriate. Remove private details before sharing. Find out what they were trying to finish and reproduce the moment it went wrong. A question about another approach is still a question.

Look for an existing rule first. Add the failing example to its checks. If the harm is different, give it the next unused ID. Keep old IDs stable so earlier decisions still make sense. Have a second person or agent try the example against the proposed fix. Record what they actually observed, including any part they couldn't test.

An example of a useful handoff after the backup test follows.

> Keep the old disk. All 4,218 photos copied, but the restore stopped on photo 3,102. The destination ran out of space. Free 8 GB there and repeat the restore into an empty folder. The backup task stays open until the restored files match.

Use this list in your own projects. Copy it, adapt the examples and keep the failures that matter to your users.
