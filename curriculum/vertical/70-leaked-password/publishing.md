# Publishing

Not posted. Publication requires the creator's understanding check and full phone review, muted and with sound.

Composition: `VR70-LeakedPassword`. Cover: `VR70-Cover`.
Video: `out/vertical/vr70-leaked-password.mp4`, 1080 x 1920, 30 fps.
Cover: `out/vertical/vr70-leaked-password-cover.png`.
The Blender render is `public/vr70/office.mp4`, from frames made by `scripts/blender/leaked-password/film.py`, and it is excluded from Git.

## Title

I deleted the password. Git still has it.

## Caption

The same copy goes on Facebook, Instagram, TikTok and YouTube Shorts.

```text
Pushed a password to GitHub and deleted it in the next commit? The old commit still has it, and so does every clone. Change the password first, then add .env to .gitignore.

#git #github #programming #coding #cybersecurity
```

## First comment

The commands go in a pinned comment rather than the caption.

```text
What the episode runs (our rebuild, made-up password, a local copy standing in for GitHub):

git log -p -S <password>      # finds every commit that added or removed it
git rm --cached .env          # stop tracking the file, keep it on disk
echo ".env" >> .gitignore     # git stops offering it
git status                    # read it before every commit

Searching 10,000 commits took 0.12 s. Toyota's key sat on public GitHub from Dec 2017 to Sep 2022 (296,019 emails, Toyota's figures). GitHub's own advice: rotate the secret first, because clones and forks keep it.
```

## After posting

Read Facebook and Instagram separately, at 15 minutes, 1 hour, 24 hours and 7 days, against VR64 and VR69 at the same age: views, non-follower share, 3-second rate, watch time per view, retention at 0:06, completion, shares and follows per thousand viewers. The pass marks are in `experiment.md` and were written before posting.

## Bilibili

Cover: `VR70-Bilibili-Cover`, 1920 x 1080, rendered to `out/vertical/vr70-leaked-password-bilibili-cover.png`. Same video.

Title and description: the English title and caption above, unchanged. English only, as an experiment from 3 Nov 2026.

Tags, ten:

```text
git, github, programming, coding, cybersecurity, version control, software engineering, computer science, web development, 3D animation
```
