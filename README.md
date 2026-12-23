# The AI cost playbook

[![License: MIT](https://img.shields.io/github/license/seyhunak/ai-cost-playbook?color=3F5A14)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/seyhunak/ai-cost-playbook?logo=github&color=3F5A14)](https://github.com/seyhunak/ai-cost-playbook/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/seyhunak/ai-cost-playbook?logo=github&color=3F5A14)](https://github.com/seyhunak/ai-cost-playbook/forks)
[![Open issues](https://img.shields.io/github/issues/seyhunak/ai-cost-playbook?logo=github&color=3F5A14)](https://github.com/seyhunak/ai-cost-playbook/issues)
[![Last commit](https://img.shields.io/github/last-commit/seyhunak/ai-cost-playbook?logo=github&color=3F5A14)](https://github.com/seyhunak/ai-cost-playbook/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-3F5A14)](CONTRIBUTING.md)

[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Co-authored by Claude Opus 5.6](https://img.shields.io/badge/Co--authored_by-Claude_Opus_5.6-D97757?logo=anthropic&logoColor=white)](https://github.com/seyhunak/ai-cost-playbook/commits/main)

Nine ways to cut your AI bill, and what each one costs you in quality. Each method gets a diagram, pseudocode, published evidence and the ways it can go wrong. It comes as a 21-page PDF, a 20-slide deck you can edit and present, an 80-second GIF of the slides and a calculator you can fill with your own numbers.

**[Read the playbook (PDF)](AI-cost-playbook.pdf)** · **[Download the slide deck (PPTX)](https://github.com/seyhunak/ai-cost-playbook/raw/main/AI-cost-playbook.pptx)** · **[Open the animated version (GIF)](AI-cost-playbook.gif)**

![Animated preview of all 20 slides, from finding where the money goes through the nine methods, how savings mislead, combining them and a worked example](AI-cost-playbook.gif)

## The idea

You can often cut an AI bill by more than half. The hard part is doing it without paying more somewhere else, in wrong answers, repeated work and unhappy users.

1. **Find out where the money goes first.** The right method for long prompts is the wrong one for long answers.
2. **Take the savings that do not touch quality first.** Prompt caching and batching keep the same model and the same text.
3. **Count the cost per solved task.** A cheap answer that is wrong still costs money, and so does fixing it.
4. **Never lower quality without a test.** If you cannot measure a loss, you will hear about it from users.
5. **Do not add savings together.** They overlap.

## The nine methods

| | How it saves | Risk to quality | Main weakness |
|---|---|---|---|
| **1. Shorter prompts** | Use fewer tokens | Medium | Can remove something you need |
| **2. Shorter answers** | Use fewer tokens | Medium | Less room to reason |
| **3. Prompt caching** | Reuse work | None expected | Useless if the start keeps changing |
| **4. Answer caching** | Reuse work | Medium | Wrong or outdated matches |
| **5. Smaller models** | Pay a lower price | High | Fails on hard cases first |
| **6. Routing** | Pay a lower price | High | Hard to beat one good model |
| **7. Batching** | Pay a lower price | None expected | Results can take a day |
| **8. Fine-tuning a small model** | Own the model | Medium | Needs data, hosting and upkeep |
| **9. Running your own model** | Own the model | High | You pay for idle hours |

The ratings are this playbook's, not measurements.

## Try the calculator

An invented help assistant answers 300,000 questions a month and solves 90% of them. The calculator shows what each method does to the bill, and to the total cost once failures are counted.

```bash
git clone https://github.com/seyhunak/ai-cost-playbook
cd ai-cost-playbook
python3 src/example/cost.py
```

It runs offline and needs only Python 3.9 or later. Shortened output:

```text
                      AI bill   Saved   Solved  Can lose  Total cost
                      $/month                     points   change, $
Today                  12,000      0%    90.0%       0.0          +0
3. Prompt caching       6,024     50%    90.0%       2.0      -5,976
5. Smaller model        6,000     50%    87.0%       2.0      +3,000

Combined 1,2,3,4,6,7    1,177     90%    88.4%       3.6      -6,023
Added up, those savings come to 170%. Together they save 90%.
```

The smaller model halves the bill and still loses money, because three points of quality cost more than it saves. "Can lose" is how far the share of solved tasks may fall before that happens.

To use your own numbers, copy `src/example/workload.json`, edit it, and choose which methods to combine:

```bash
python3 src/example/cost.py --workload mine.json --combine 1,2,3,7
```

**Only the token prices are real.** They are Anthropic's list prices from 23 December 2026, kept in [`prices.json`](src/example/prices.json). Prices change often, so check them first. The traffic, the quality losses, the cache hit rates, the cost of a failure and the cost of servers and staff are invented, and different numbers can reverse the ranking. The calculator assumes that small quality losses add up, and leaves out the work of building and running a cache or a router.

## What's inside

| Topic | PDF page | Slide |
|---|---|---|
| Five rules | 2 | – |
| Find your saving | 3 | 2–3 |
| Before you cut anything | 4 | 4 |
| The nine methods | 5–13 | 5–13 |
| Side-by-side comparison | 14 | 14 |
| When a saving is not one | 15 | 15 |
| Combining them | 16 | 17 |
| Cost per solved task | 17 | 16 |
| A worked example | 18 | 18 |
| Order of steps | 19 | – |
| Printable checklist | 20 | – |
| Sources | 21 | 20 |

The deck has speaker notes on every slide. Its charts, tables and diagrams are native objects, and its colors come from the theme, so you can rebrand it in PowerPoint.

## Sources

| Source | Used for |
|---|---|
| [Jiang and others, 2023](https://arxiv.org/abs/2310.05736) | Shorter prompts. Authors testing their own tool |
| [Xu and others, 2025](https://arxiv.org/abs/2502.18600) | The limits of short reasoning |
| [Anthropic, 2026](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) | Shorter answers, smaller models, cost per solved task. Testing its own models |
| [Lumer and others, 2026](https://arxiv.org/abs/2601.06007), [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Prompt caching |
| [Regmi and Pun, 2024](https://arxiv.org/abs/2411.05276), [Schroeder and others, 2026](https://arxiv.org/abs/2502.03771) | Answer caching. Authors testing their own tools |
| [Ong and others, 2025](https://arxiv.org/abs/2406.18665), [Li and others, 2026](https://arxiv.org/abs/2601.07206) | Routing. The first tests its own tool, the second compares ten methods |
| OpenAI, [batches](https://developers.openai.com/api/docs/guides/batch) and [completion windows](https://developers.openai.com/api/docs/guides/background), [Anthropic](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | Batching |
| [Zhao and others, 2024](https://arxiv.org/abs/2405.00732) | Fine-tuning. By Predibase, which sells it |
| [Patil, 2026](https://arxiv.org/abs/2606.11690), [Pan and others, 2025](https://arxiv.org/abs/2509.18101) | Running your own model |
| [Kapoor and others, 2024](https://arxiv.org/abs/2407.01502) | Cost of agents |
| [Anthropic price list](https://platform.claude.com/docs/en/about-claude/pricing) | Prices, read on 23 December 2026 |

Several are preprints, and many tested models that have since been replaced. They use different tests, so do not compare numbers across pages. Anthropic and OpenAI sell AI models.

The grouping, ratings, thresholds and order of steps are this playbook's recommendations, not findings from these sources. The pseudocode is illustrative and has not been run. The calculator has been run and tested.

### Not affiliated

This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named here, including Anthropic and OpenAI. Names and trademarks belong to their owners. Nothing here is financial advice.

## Build it yourself

You need Node.js 18 or later and Python 3.9 or later. The PDF build downloads fonts from Google Fonts, so it needs a network connection.

```bash
npm install
npx playwright install chromium
npm test
npm run build
```

`npm run build` makes the PDF and the deck. To make one, use `npm run pdf` or `npm run deck`.

The GIF is made separately from the finished deck. It needs [Poppler](https://poppler.freedesktop.org/) and [ffmpeg](https://ffmpeg.org/). Export the deck to PDF from Keynote, PowerPoint or another app, then run:

```bash
npm run gif -- slides.pdf
```

On a Mac, `npm run gif` without a file tries to export through Keynote for you.

Edit the sources, not the finished files:

```text
src/content/methods.json   The nine methods, shared by the PDF and the deck
src/playbook/build.py      The other PDF pages, diagrams and styles
src/deck/build.js          The other slides, charts and speaker notes
src/deck/gif.js            GIF export from the finished deck
src/example/               The calculator, its prices, workload and tests
```

## Contributing

Corrections, newer prices, better evidence and lessons from real bills are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

See also the companion playbooks on [AI evals](https://github.com/seyhunak/ai-evals-playbook), [RAG architectures](https://github.com/seyhunak/rag-architectures-playbook), [agent security](https://github.com/seyhunak/agent-security-playbook), [MCP implementation](https://github.com/seyhunak/mcp-implementation-playbook) and [AI-native software delivery](https://github.com/seyhunak/ai-native-sdlc-playbook).

## License

[MIT](LICENSE). You can use, adapt and share the playbook and its source, including commercially, if you keep the copyright notice. Cited figures belong to their publishers.
