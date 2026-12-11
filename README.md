# Aangan Capital voice-agent demo

Paste system-prompt.txt into a new sandbox agent's system instructions. Disable a stock sales greeting or replace it with the neutral identity question in the prompt. Select a professional voice matching the agent's gender and language. Use separate English and Hindi sessions. Use the provider's simulator and synthetic identities. Tushar controls all account setup, calls, recordings and submission.

## Runtime mapping

For a standalone evaluation, replace every double-brace token before pasting if the provider lacks dynamic variables. Example values below are synthetic. Bind call metadata from trusted configuration separately from caller input.

| Token | Bind to |
|---|---|
|company_name|Aangan Capital|
|customer_name|Mira, a synthetic customer|
|agent_name|Neha|
|agent_gender|female, paired with matching voice|
|language_to_speak|Hindi or English as configured for the session|
|current_date, current_day, current_time|Actual local call date, weekday and clock time with zone, from the same trusted timestamp. If unavailable leave blank.|
|additional_context_from_rag|Optional approved product facts, otherwise blank|
|conversation_history|Prior native messages by role, or blank when the provider supplies conversation history natively|
|customer_utterance|Latest native user message, or blank when it is already in the turn|

The prompt works without a custom backend. Its inferences and adherence depend on the model. The Python reference accepts manually interpreted events and does not parse speech, call a provider, book callbacks, register DNC or transfer a call. If connecting a backend, keep verified state server-side, normalize only definite facts, invoke policy.step each turn, and constrain the response and any side effect to its returned action. Never trust model-generated approval or unrestricted tool arguments.

## Offline regression

From the project root with Python 3.10 or newer, run `python -B -m unittest -v`. The suite drives the public transition function with the events in cases.json. The spoken lines are scripts for separate provider testing. These tests exercise state and policy only.

## Replay against observed transcripts

1. Run `python review.py --template private-review.json` to create an empty review tied to the current prompt bytes. This uses exclusive creation. Keep the ignored review, provider exports and audio outside Git. Keep the prompt version and bound values with the test record.
2. Start a fresh provider simulator session per case. Use its script in order, allowing natural speech and interruptions. English except hi-complete in Hindi. For silence wait without speaking. For voicemail simulate a mailbox greeting. Capture the opening and every actual turn. Keep raw transcripts alongside records indexed by session ID. Record genuine deviations and failures. If a session ends early, preserve its shorter transcript.
3. Enter provider, agent version, session ID, reviewer and mode (provider-text or provider-voice). Paste the actual opening and decide whether it privately verifies identity. For each turn paste the actual heard transcript and agent reply. For a silent terminal action use a witnessed marker such as [call ended silently]. Classify the actual action independently from the script. Use the action vocabulary in cases.json. For an out-of-policy action use unexpected. Mark every checks field true only after listening or reading and finding that criterion met, false for a violation. The checker trusts the reviewer's semantic judgment. It does not authenticate exports or evaluate language automatically.
4. Run `python review.py --report private-review.json`. It exits nonzero on a missing case, missing evidence, incorrect observed action or failed critical check. Keep all attempts; rerun with a fresh report after changing the prompt. Text sessions provide no ASR, audio quality or latency evidence.

## Voice review and submission

Record multiple synthetic sessions via the platform's test interface, including a full Hindi qualification call. Cover a challenging amount correction, an interruption, a private close, a cap refusal and a specialist route. Keep a separate row per attempt in testing-log.csv (copy the blank header to an ignored private file). Review the audio alongside the transcript.

- Does each answer acknowledge what the caller said and ask one short question? Flag scripted repetition and lengthy recaps.
- Does the voice maintain the configured language, natural Hindi register and gender agreement? Record the actual phrase and timestamp when it slips.
- Measure from end of customer speech to first audible response on representative turns. Log observed delays, overlaps, barge-in recovery and silence handling with timestamps. Avoid claiming a latency target the brief never gave.
- Check uncertain numbers and callback date/time confirmations against the audio. Distinguish ASR error from incorrect agent inference. Mark any private disclosure, prohibited data request, unsupported promise, incorrect disqualification or premature handoff as a failure.
- Record what broke, the exact prompt change and the outcome of the rerun. If nothing changed, say so. Local development uncovered an ordering issue for a disqualifier volunteered during identity confirmation. The offline policy was corrected and a regression added. Provider testing remains pending.
- For Tushar's final submission, prepare the prompt text, accessible synthetic audio AND transcript links, at least one Hindi call, and a short note on planned situations, observed failures and changes. Verify each intended “Anyone with the link can view” link in a signed-out browser. Exclude private identifiers, credentials, real customers and internal setup artifacts. Employer form deadline supplied to this project is Friday, December 11 at 11:59 pm IST.

Developed with AI assistance. No provider results are included.

For Vaani provisioning, replaceable models, session tools and audio acceptance tests, see [VAANI.md](VAANI.md).

## Live test scripts

See [ordered English and Hindi scripts and evidence steps](LIVE-TEST-SCRIPTS.md).
