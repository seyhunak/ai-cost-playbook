# Contributing

Thanks for helping improve the playbook.

## What helps most

- **Corrections:** a wrong figure, a broken link or an unclear passage.
- **Better evidence:** newer or more independent sources, especially ones that contradict the playbook.
- **Field experience:** a saving that worked, or one that backfired. Remove anything confidential first.

For a small fix, open a pull request. For a new method or section, open an issue first.

## Making a change

1. Edit the source in `src/`, not the PDF or PPTX directly. The nine methods live in `src/content/methods.json`, which feeds both.
2. Run `npm test` and `npm run build`. The PDF step prints how full each page is and lists any overflow.
3. Look at the pages and slides you changed.
4. Update the README if the fact appears there too.
5. Commit the rebuilt PDF and PPTX with your source change. The GIF is exported from the deck by hand, so say in the pull request if your change makes it out of date.

If you change the prices or the example workload, the numbers on PDF pages 4 and 16 to 18, slides 4 and 16 to 18 and in the README need updating too. The builds stop if the main totals no longer match the text.

## Standards for content

- Link every figure to its source, and say who was measured and what was compared.
- Date every price, and link to the official price list.
- Check that a preprint has not been withdrawn.
- Say when a source sells something related to its finding, or is testing its own method.
- Label models, estimates and invented examples as such.
- Keep recommendations separate from research findings.
- Use plain language, and define a term the first time it appears.
