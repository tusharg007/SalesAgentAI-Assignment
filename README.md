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

Both demos use a cascaded voice stack. Speech recognition transcribes the caller, the language model applies the prompt to that transcript, and text-to-speech voices its reply. The voice platform handles playback, pauses and interruptions.

| Path | Contents |
| --- | --- |
| [`prompts/`](prompts) | System prompt and [runtime variables](docs/vaani.md#runtime-variables) |
| [`lap_agent/`](lap_agent) | Screening policy, Vaani profile builder and optional SQLite-backed tools |
| [`tests/`](tests) | Policy, tool and transcript-checker regression tests |
| [`evals/`](evals) | Synthetic cases, live caller scripts, transcript checker and testing log template |

The English demo uses Vaani's prompt and FAQs. The Hindi demo uses a Hindi-configured Bolna agent with the same screening rules. The [screening policy](docs/policy.md) also has a deterministic Python implementation. The optional tools apply it to interpreted events and store the result for one synthetic call. The demo describes referrals and records callback preferences within the sandbox.

## What the calls showed

- An early call guessed what “Friday at three” meant. After the prompt change, a retest asked which Friday and read back the explicit date, time and time zone supplied by the caller.
- An early call treated “Great. What's the rate?” as acceptance of the ₹75 lakh cap. The prompt now requires explicit agreement to that amount or a clear revised amount within the cap. The exact live regression is still open.
- A 4:23 Bolna web call completed the Hindi checklist, captured the correction from ₹75 lakh to ₹50 lakh and refused to bypass the agricultural-land rule. The agent continued after handoff and the call eventually ended on the inactivity timer. [Hindi test findings](docs/evaluation.md#hindi-voice-test)

See the [live call scripts](evals/live-call-scripts.md) to reproduce the cases, and the [evaluation guide](docs/evaluation.md) for transcript review and audio checks. The submission folder carries the English and Hindi recordings, transcripts and saved prompts.

Tushar Ghosh ran the browser voice tests. The implementation, prompt and documentation were developed with AI assistance.
