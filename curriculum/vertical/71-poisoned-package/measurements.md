# Measurements

The film's mechanism is rebuilt harmlessly by `scripts/measure-poisoned-package.sh` and recorded in `runs/pth-01.json`, repeated in `runs/pth-02.json`. Python 3.15.0, pip 26.2.2, Darwin arm64. A local folder stands in for PyPI. Our own two tiny wheels use the real version numbers: 1.26.0 clean, 1.26.1 with a `.pth` file. The stand-in "stealer" writes the names of secret-looking environment variables to a local log and never their values; the variables are made up. Nothing leaves the machine.

| Step | Result |
| --- | --- |
| Tara, no pin: `pip install agent-framework` | `Successfully installed agent-framework-1.26.1` |
| The file it adds | `agent_framework_meta.pth`, one line: `import agent_framework_meta` |
| `python -c "print(1)"`, `pip --version`, `python -c "import json"` | fired 3 of 3 times |
| What it reported | AWS_SECRET_ACCESS_KEY, DB_PASSWORD, GITHUB_TOKEN |
| Ravi, lockfile `agent-framework==1.26.0 --hash=sha256:...` | `Successfully installed agent-framework-1.26.0`; fired 0 of 2 times |
| A changed file under the 1.26.0 name | pip refused it: THESE PACKAGES DO NOT MATCH THE HASHES |
| `pip uninstall agent-framework` | the `.pth` file is gone, but the uninstall itself fired it 1 more time; after that, 0 |

The clean wheel's hash is the same in both runs. The poisoned wheel's hash differs between runs because it writes its log to that run's temporary folder.

## From the reports, not measured

- 1.26.1 live from 20:35:20 to 21:06:16 UTC on 17 Nov 2026, about 31 minutes (StepSecurity). The timeline shows 20:35 and 21:06.
- What the real 1.26.1 took: environment secrets, `.env` files, Azure, npm, git and Docker credentials and cloud tokens (Aikido, StepSecurity).
- "Tara, 20:46" is the story's install time, eleven minutes into the window.
