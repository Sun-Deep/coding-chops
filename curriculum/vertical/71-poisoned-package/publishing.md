# Publishing

Not posted. Publication requires the creator's understanding check and full phone review, muted and with sound.

Composition: `VR71-PoisonedPackage`. Cover: `VR71-Cover`.
Video: `out/vertical/vr71-poisoned-package.mp4`, 1080 x 1920, 30 fps.
Cover: `out/vertical/vr71-poisoned-package-cover.png`.

## Title

Microsoft's own package stole my keys.

## Caption

```text
A poisoned version of Microsoft's agent-framework sat on PyPI for 31 minutes and stole keys every time Python started. A lockfile with the exact version and hash would have stopped it.

#python #cybersecurity #programming #coding
```

## First comment

```text
What it did, rebuilt harmlessly (our own tiny package, nothing leaves the machine):

pip install agent-framework          # took the poisoned 1.26.1
cat site-packages/agent_framework_meta.pth
import agent_framework_meta          # runs on EVERY Python start
python -c "print(1)"                 # fired. So did pip --version.

The fix: pin the version and its hash.
agent-framework==1.26.0 --hash=sha256:...
pip install --require-hashes -r requirements.lock

Times and details: Aikido and StepSecurity, 17 to 18 Nov 2026. If you installed it, rotate every secret from a clean machine.
```

## Bilibili

Cover: `VR71-Bilibili-Cover`, rendered to `out/vertical/vr71-poisoned-package-bilibili-cover.png`. English title and caption, unchanged.

Tags, ten:

```text
python, pypi, cybersecurity, supply chain attack, microsoft, programming, coding, pip, software engineering, 3D animation
```
