# Sources

- Toyota's disclosure, as reported by TechCrunch, 12 Oct 2022: part of the T-Connect source code was published to a public GitHub repository by a subcontractor in December 2017, with an access key to the data server; it was public until 15 September 2022, and 296,019 email addresses and customer management numbers were at risk. https://techcrunch.com/2022/10/12/toyota-customer-email-addresses-exposed/
- The Register, 11 Oct 2022, the same timeline and figure. https://www.theregister.com/2022/10/11/toyota_source_code_email_leak/
- GitHub Docs, Removing sensitive data from a repository: revoke or rotate the secret first; after a history rewrite, copies can persist in clones and forks, can stay reachable by SHA in cached views on GitHub, and through pull requests that reference them. https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- Git documentation for `git log -S` (the pickaxe), `git reset --soft`, `git push --force`, `git rm --cached` and `gitignore`: https://git-scm.com/docs

Toyota's figures are said as "nearly five years" and "almost three hundred thousand" and shown on screen as 296,019 and December 2017 to September 2022, credited to Toyota. Nothing in the film claims who found the key or whether anyone used it.
