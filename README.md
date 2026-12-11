# Aangan Capital LAP voice agent

Neha calls an existing customer, verifies who answered, and asks the questions needed for preliminary loan-against-property screening. A clear request about an existing loan on the same property goes to a transfer specialist. The agent can note a callback preference and explain the next step.

## Try it locally

Use Python 3.10 or later. The project uses the standard library. Run these commands from the repository root.

```sh
python -B -m unittest -v
python -m lap_agent.vaani --language en
python -m lap_agent.vaani --language hi
```

The last two commands print Vaani configurations locally. [Vaani setup](docs/vaani.md) covers provisioning in an evaluator's workspace and choosing the speech components.

## How it works

The demo uses Vaani's cascaded voice stack. Speech recognition transcribes the caller, the language model applies the prompt to that transcript, and text-to-speech voices its reply. Vaani handles playback, pauses and interruption.

| Path | Contents |
| --- | --- |
| [`prompts/`](prompts) | System prompt and [runtime variables](docs/vaani.md#runtime-variables) |
| [`lap_agent/`](lap_agent) | Screening policy, Vaani profile builder and optional SQLite-backed tools |
| [`tests/`](tests) | Policy, tool and transcript-checker regression tests |
| [`evals/`](evals) | Synthetic cases, live caller scripts, transcript checker and testing log template |

The recorded demo uses Vaani's prompt and FAQs. The [screening policy](docs/policy.md) also has a deterministic Python implementation. The optional tools apply it to interpreted events and store the result for one synthetic call. The demo describes referrals and records callback preferences within the sandbox.

## What the calls showed

- An early call guessed what “Friday at three” meant. After the prompt change, a retest asked which Friday and read back the explicit date, time and time zone supplied by the caller.
- An early call treated “Great. What's the rate?” as acceptance of the ₹75 lakh cap. The prompt now requires explicit agreement to that amount or a clear revised amount within the cap. The exact live regression is still open.
- The recorded agent was configured for English. The prompt included Hindi instructions, and the Hindi speech path still needs an end-to-end call with a Hindi profile. Some English calls also continued after a closing disposition.

See the [live call scripts](evals/live-call-scripts.md) to reproduce the cases, and the [evaluation guide](docs/evaluation.md) for transcript review and audio checks. The submission folder carries the synthetic recordings, transcripts and saved English prompt.

Tushar Ghosh ran the browser voice tests. The implementation, prompt and documentation were developed with AI assistance.
