## Common mistakes

| Mistake | Fix |
|---|---|
| Writing a licence or copyright holder into the `name` table | Ask the user. Unreachable: use the placeholder defaults above. |
| Setting `fsType` 0 because the font is meant for the web | `fsType` is the user's choice. The unreachable default is 2. |
| Delivering your own design choices as final | Get approval in a message, or label the run DRAFT. |
| Dropping characters from the set (such as punctuation) | The character set is the user's. Ask, and list it in full in `SPEC.md`. |
| Results only in terminal output or the report | Write `VERIFICATION.md` from the template. |
| Overwriting the last build | Save each build in `versions/`; never overwrite a version folder. |
| A screenshot or specimen older than the delivered font | Re-run the checks and re-render after the last build. |
| No kerning-pair sheet, or kerning silently skipped | Render `pairs`. Without pairs, record kerning as not applicable with the reason. |
| No README or no stand-alone `fonts.css` | Both are deliverables. |
| Private Use Area symbols with no note on meaning | Add the README section from the template. |
| x-height and cap height in a symbols-only font | Declare a symbol box and vertical alignment instead. |

## Rationalizations

| Excuse | Reality |
|---|---|
| "The licence is flagged in my summary, so choosing it myself is fine" | The user chooses it. Ask, or write the placeholder default. |
| "fsType 0 is OK for print and web" | What the file should allow is the user's decision. |
| "The user isn't here, so my choices are final" | Your review is not approval. Ship a labelled DRAFT. |
| "All checks pass" | A count is not a record. Write each result with its expected and actual values. |
| "The screenshot exists" | It shows the build it was taken from. Re-render after the last build. |
| "Spacing judged by eye" | That is self-review. Render the pair sheet, run the critic, ask the user. |

## Red flags

- You are about to write a licence, copyright holder, `fsType` or version the user did not give you.
- You are about to write "approved", "final" or "done" and the user has not said so in a message.
- A specimen or screenshot you cite is older than the font file it shows.
- A check result exists only in terminal output.
- A build is about to replace an earlier one outside `versions/`.
- A deliverable from the list above does not exist yet.
