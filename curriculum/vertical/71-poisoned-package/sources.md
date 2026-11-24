# Sources

- Aikido, 17 Nov 2026, Two malicious agent-framework releases hit PyPI in 33 minutes: 1.26.1 added `agent_framework_meta.pth`, whose line Python's site module runs at every interpreter start, even when the package is never imported (pytest and pip trigger it); it collected tokens, passwords, `.env` files and cloud credentials and posted them to a webhook; the package gets about 190,000 downloads a month; it was uploaded with valid publishing credentials, and how those were obtained is not known. https://aikido.dev/blog/two-malicious-agent-framework-releases-hit-pypi-in-33-minutes
- StepSecurity, 18 Nov 2026: 1.26.1 uploaded 20:35:20 UTC and quarantined 21:06:16; 1.26.2 uploaded 2 min 23 s after that and quarantined 8 minutes later; 1.26.0 is the last clean version; advice to rotate credentials from a clean system and use a hash-pinned lockfile. https://www.stepsecurity.io/blog/microsoft-agent-framework-pypi-package-compromised
- BleepingComputer, 18 Nov 2026: roughly 200,000 monthly downloads; it remains unclear how the attacker gained access. https://bleepingcomputer.com/news/security/microsofts-agent-framework-pypi-package-compromised-to-steal-credentials
- Python documentation, `site` module: lines in `.pth` files that start with `import` are executed at startup. https://docs.python.org/3/library/site.html

Nothing in the film claims who the attacker was, how they got access, or how many people installed the poisoned versions. Tara, her CI run and her 20:46 install are the story.
