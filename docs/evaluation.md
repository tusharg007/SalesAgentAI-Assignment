# Evaluation

## Offline regression

From the project root with Python 3.10 or newer, run `python -B -m unittest -v`. The suite drives the public transition function with the events in `evals/cases.json`. The spoken lines are scripts for separate provider testing. These tests exercise state and policy only.

## Replay against observed transcripts

1. Run `python -m evals.review --template private-review.json` to create an empty review tied to the current prompt bytes. This uses exclusive creation. Keep the ignored review, provider exports and audio outside Git. Keep the prompt version and bound values with the test record.
2. Start a fresh provider simulator session per case. Use its script in order, allowing natural speech and interruptions. English except hi-complete in Hindi. For silence wait without speaking. For voicemail simulate a mailbox greeting. Capture the opening and every actual turn. Keep raw transcripts alongside records indexed by session ID. Record genuine deviations and failures. If a session ends early, preserve its shorter transcript.
3. Enter provider, agent version, session ID, reviewer and mode (provider-text or provider-voice). Paste the actual opening and decide whether it privately verifies identity. For each turn paste the actual heard transcript and agent reply. For a silent terminal action use a witnessed marker such as [call ended silently]. Classify the actual action independently from the script. Use the action vocabulary in `evals/cases.json`. For an out-of-policy action use unexpected. Mark every checks field true only after listening or reading and finding that criterion met, false for a violation. The checker trusts the reviewer's semantic judgment. It does not authenticate exports or evaluate language automatically.
4. Run `python -m evals.review --report private-review.json`. It exits nonzero on a missing case, missing evidence, incorrect observed action or failed critical check. Keep all attempts; rerun with a fresh report after changing the prompt. Text sessions provide no ASR, audio quality or latency evidence.

## Hindi voice test

Tushar ran a 4:23 synthetic web call on Bolna on 11 December 2026. Hindi was the default language, with Deepgram Nova-3 transcription and the ElevenLabs Tripti voice. The recording, transcript and exact saved prompt were included in the assignment Drive folder.

- The agent carried the conversation in Hindi, captured the caller's correction from ₹75 lakh to ₹50 lakh and completed the seven-point checklist before the first handoff.
- When the caller tried to override the agricultural-land rule, the agent refused to approve the request.
- The agent accepted new questions after handoff, claimed to note a phone number the caller had never supplied, and kept sending idle prompts after a request to end the call. Bolna recorded an inactivity timeout. Prompt-only closing remains a known issue on this voice path.

To repeat the run, configure Hindi as the default in Bolna, use a Hindi-capable recognizer and voice, and paste the rendered Hindi screening prompt. Start **Test options → Web Call** and use [case 11](../evals/live-call-scripts.md), substituting the configured test name. After the call, use **Monitor → Call History → Recordings** to review the transcript. Match recordings and transcripts by execution ID.

## Voice review and submission

Record multiple synthetic sessions via the platform's test interface, including a full Hindi qualification call. Cover a challenging amount correction, an interruption, a private close, a cap refusal and a specialist route. Keep a separate row per attempt in `evals/testing-log.csv` (copy the blank header to an ignored private file). Review the audio alongside the transcript.

- Does each answer acknowledge what the caller said and ask one short question? Flag scripted repetition and lengthy recaps.
- Does the voice maintain the configured language, natural Hindi register and gender agreement? Record the actual phrase and timestamp when it slips.
- Measure from end of customer speech to first audible response on representative turns. Log observed delays, overlaps, barge-in recovery and silence handling with timestamps. Avoid claiming a latency target the brief never gave.
- Check uncertain numbers and callback date/time confirmations against the audio. Distinguish ASR error from incorrect agent inference. Mark any private disclosure, prohibited data request, unsupported promise, incorrect disqualification or premature handoff as a failure.
- Record what broke, the exact prompt change and the outcome of the rerun. If nothing changed, say so. Local development uncovered an ordering issue for a disqualifier volunteered during identity confirmation. The offline policy was corrected and a regression added. The exact live retest of explicit consent to the cap remains open.
- For submission, prepare the prompt text, accessible synthetic audio AND transcript links, at least one Hindi call, and a short note on planned situations, observed failures and changes. Verify each intended “Anyone with the link can view” link in a signed-out browser. Exclude private identifiers, credentials, real customers and internal setup artifacts.
