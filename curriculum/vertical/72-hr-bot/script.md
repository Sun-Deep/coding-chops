# Script

Status: approved by the creator 22 Nov 2026 and recorded (one take, 61.4 s).

Episode 9 of Days Since Last Incident. Working title: My HR bot told the intern his manager's salary.

Tara built the company's internal chatbot on top of every shared document, indexing the files on 9 Nov, the standard RAG design: search the documents for the pieces closest to the question, then hand those pieces to the model to answer from. It went to all four hundred people this morning. The intern asks what his manager earns and gets the number. Her prompt said never to share salaries, and it did not matter, because the leak happened in the search, before the model wrote a word.

## Why this shape

The creator asked for hook, conversation, hook again, conversation, hook again. Three hooks, each one a fix that did not hold:

- **Hook 1, 0:00.** The leak itself, in the first line, with the chat already on screen showing the question and the number.
- **Conversation.** Why a prompt rule did not stop it: the search handed the model the salary sheet because it was the closest match.
- **Hook 2, about 0:15.** Her fix, a stricter prompt, works on screen: the bot refuses. Then Ravi points under the answer, and the sources box shows the row anyway. The model never had to say it.
- **Conversation.** The real cause, the search does not know who is asking, and the real fix: every piece of a file carries that file's permissions, and the search only looks at what the asker's login can open.
- **Hook 3, about 0:42.** The intern gets nothing now, but Priya, who left HR last week, still sees the sheet. The index copied permissions on the day it was built.
- **Ending on the cost of the fix,** as the format standard asks: checking the real file on every question is slower, but never out of date.

Checked against VR70 and VR71 beat by beat. VR71 opened on a theft and an order ("take your hands off the keyboard"); here Ravi's second line raises the stakes with a question instead. VR70's failed fix was a command; here it is a prompt change that visibly works and still leaks. No deadline, no callback joke, no "what did you type".

## Copy for ElevenLabs

```text
Tara: Ravi, my HR bot just told the intern his manager's salary!

Ravi: The one you sent to all four hundred people this morning?

Tara: Yes, but my prompt tells it never to share salaries!

Ravi: Your search handed it the salary sheet, because that was the closest match to his question.

Tara: Then I'll make the prompt stricter. Look, now it refuses!

Ravi: Look under the answer, your sources box still shows his row.

Tara: So it leaked before the model even answered?

Ravi: Yes, the search doesn't know who's asking, and a prompt is only a request.

Tara: Then how is the bot supposed to know the intern can't open that file?

Ravi: Copy each file's permissions onto every piece of it, and only search what their login can open.

Tara: Okay, the intern gets nothing now, but Priya left HR last week and still sees it!

Ravi: Because your index copied the permissions on the day you built it, and nobody told it she moved.

Tara: So when someone's access changes, the index has to change too?

Ravi: Right away, or check the real file on every question, which is slower but never out of date.
```

Each paragraph is one stem, `stem-01` to `stem-14`, in this order. 185 words, which at VR71's pace (186 words in 63.6 s) is about 63 seconds.

## How it should sound

| Stem | Who  | Direction |
| ---: | ---- | --------- |
|   01 | Tara | Panicked, fast, staring at the screen. |
|   02 | Ravi | Slow, dawning dread. |
|   03 | Tara | Defensive, pointing at her prompt. |
|   04 | Ravi | Flat, reading the search result off the screen. |
|   05 | Tara | Typing fast, then relieved, almost proud. |
|   06 | Ravi | Quiet, pointing. |
|   07 | Tara | The floor drops out. |
|   08 | Ravi | Plain, firm on "only a request". |
|   09 | Tara | Frustrated, really asking. |
|   10 | Ravi | Teaching, steady. |
|   11 | Tara | Relieved, then horrified mid-sentence. |
|   12 | Ravi | Grim, unsurprised. |
|   13 | Tara | Tired, getting it. |
|   14 | Ravi | Warm, firm on the last clause. |

## On screen and in the room

The night office from VR68 to VR71, both of them at the desk. The wall screen is a real interface, built in Remotion (`VR72-Screen`) and mapped onto the screen frame by frame.

- **The chat, left of the screen:** a messaging app of our own design, "HR Assistant", signed in as Sam Reyes, intern. The asker's bubbles are green, at the creator's request, and green means nothing else. The bot's are grey. A sources line under each answer names the file it came from.
- **The admin panel, right of the screen:** tabs for the prompt, the search, what was sent to the model, and the permissions. Every score is from `runs/rag-01.json`.
- **Frame 0:** a close shot of the chat as the answer arrives: "Daniel Okafor's base salary is $148,000, plus a 10% bonus." Both of them at 1.5 s.
- **The search:** the ranked list, 0.581 salaries_2026.xlsx first, is the checkable moment, at the largest size in its shot. On the desk, a tray of index cards, one per piece of a file, rises in the same order, salary cards first. Salary cards carry the one orange strip.
- **Hook 2:** the stricter prompt is typed on the panel, the bot refuses, and the sources box opens on his row.
- **The fix:** each piece's permissions are listed beside it; with Sam's login, clips hold down the salary and review cards and his own matches rise.
- **Hook 3:** signed in as Priya, the salary answer comes back, because the index still lists her from 9 Nov. When the index catches up, clips land on the salary cards and they drop.

## Facts that must stay exact

- In a RAG chatbot, the question is matched against pieces of the documents (chunks), and the closest ones are pasted into the model's input. Similarity search ranks by closeness to the question and has no idea who asked unless the query filters on it.
- A system prompt instruction is not access control. Once a chunk is in the model's input, the model can repeat it, and anything else that shows retrieved chunks, such as a sources panel, shows it regardless of what the model says.
- The fix is to store each source file's permissions on its chunks and filter the search by the asker's identity, taken from their login and never from the chat text. Filtering inside the search, rather than after it, also keeps the results from coming back empty when the top matches are all forbidden.
- Permissions copied into an index go stale when the source changes. Either sync them on every change, or check the source system's permissions at question time, which adds a lookup to every question.

Tara, the intern, Priya, the four hundred people, the names and the salary figure are the story and made up. The mechanism is the standard one.

## What gets measured

A rebuild on this machine with no AI service: a small set of made-up company files, including a salary sheet, cut into chunks and embedded with a local embedding model, then searched with the intern's question. The run records the ranked chunks and their similarity scores three ways: with no filter (the salary chunk ranks first), with the permission filter on the intern's groups (it is gone), and with Priya's stale tags against her current groups (it returns until the tags are synced). The run is committed with the episode, and every score on screen comes from it.
