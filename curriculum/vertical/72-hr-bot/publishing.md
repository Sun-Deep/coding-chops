# Publishing

Not posted. Publication requires the creator's understanding check and full phone review, muted and with sound.

Composition: `VR72-HrBot`. Cover: `VR72-Cover`.
Video: `out/vertical/vr72-hr-bot.mp4`, 1080 x 1920, 30 fps.
Cover: `out/vertical/vr72-hr-bot-cover.png`.

## Title

My HR bot told the intern his manager's salary.

## Caption

```text
Her prompt said never share salaries. The search handed the model the salary sheet anyway, because it never checked who was asking.

#ai #chatbot #programming #systemdesign
```

## First comment

```text
The fix, in one line of the search:

results = index.search(question, filter={"allowed": user.groups_from_login()})

Not in the prompt. Not after the search. Inside it, from the login.

Scores in the video are from our own rebuild: all-MiniLM-L6-v2, made-up files, run committed.
```

## Bilibili

Cover: `VR72-Bilibili-Cover`, rendered to `out/vertical/vr72-hr-bot-bilibili-cover.png`. English title and caption, unchanged.

Tags, ten:

```text
ai, chatbot, rag, llm, system design, programming, coding, software engineering, security, 3D animation
```
