# Vaani setup

This profile targets vaani.dev (api.vaanivoice.ai). From the repository root, run `python -m lap_agent.vaani --language hi` or use en for English. This previews the complete create-agent payload offline. To provision in your own Vaani workspace, set VAANI_API_KEY in your local secret environment and add --create. It creates an agent and displays its ID. Never paste your key into a browser widget, this repository, or someone else's deployment. Each evaluator owns their agent, key, usage and billing limits. A key for one workspace does not imply access to another workspace's agent. Choose a matching professional female voice and confirm the greeting in the console before testing. Configure the actual trusted clock per call if available. The preview intentionally leaves it blank.

## Runtime variables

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

## Managed voice and replaceable components

The default profile uses Vaani's managed STT, conversational LLM and TTS. Set the three component blocks separately through the console, or pass --stack followed by a local JSON file containing the documented ears, brain and mouth objects from a compatible configuration. Keep all provider credentials in Vaani's secret settings. Re-run the same calls when changing any component. Select the low-latency streaming option where available. The provider owns playback and endpointing. Streaming and cancellation require an audio session to verify. Vaani also documents a BYOL WebSocket protocol for external models: a response_id follows every streamed text chunk to speech synthesis and content_complete ends the stream. The included deployment uses the managed model.

## Hindi speech

The saved Vaani agent used for the English recordings had **English** selected in Vaani's Persona settings. The Hindi wording in the system prompt gave the language model instructions for how to reply. In the voice pipeline, speech-to-text has already processed the audio before the model reads that prompt. Text-to-speech renders the model's reply using the configured voice. Prompt wording alone cannot select those speech settings or recover a caller turn missing from the transcript.

The transcript from one attempted run started with requests to speak louder and no corresponding caller text. That supports checking audio capture and recognition first. It does not isolate whether the microphone, voice detection or recognition contributed, or establish a synthesis failure. A separate Hindi profile is generated with `--language hi`, a Hindi greeting and explicit language selection. The JSON preview checks configuration only. The submission's Hindi call was run on Bolna. Vaani's Hindi speech path remains unverified. [Hindi test findings](evaluation.md#hindi-voice-test)

To isolate the failure, select Hindi with a compatible recognizer and a Hindi-capable female voice. Start with case 11 from the [live call scripts](../evals/live-call-scripts.md#ordered-vaani-test-scripts-and-evidence). Compare what the caller said with the transcript, then compare the agent's reply text with playback. Missing caller words point upstream of the LLM. An accurate caller transcript followed by English reply text points to the model or its instructions. Correct Hindi reply text with poor playback points to synthesis. Repeat with the noisy amount correction in case 12 and record the component settings with both results.

## Connect the deterministic tools

For a serial sandbox evaluation, run one instance per synthetic call. Generate a new random 32-byte or longer bearer secret for LAP_TOOL_SECRET, and run `python -m lap_agent.voice_tools private-session-001.sqlite`. A restart with the same database resumes the same call. For each new call, provision a fresh database AND secret before use. Bind the instance to that call outside the model. Never attach one instance to a shared, concurrent agent. Vaani requires an evaluator-owned HTTPS reverse proxy to the loopback tool port with a request timeout and body limit. Configure the secret as a static Authorization: Bearer header in the tool integration. Test reachability before starting a session. The default profile is prompt-only until these tools are registered. Do not expose the local HTTP server directly.

Register POST JSON tools named memory, knowledge and advance at their same-named paths. memory takes {} and returns the current call's state and next_turn. knowledge takes {"topic":"rates"}; supported topics are offer, ownership, documents, tenure and rates. Unknown or private queries return null. advance takes {"turn":1,"event":{"verified":true}}. It validates input, runs the policy and atomically records the transition and sandbox disposition. Use the tool schema from `python -m lap_agent.tool_schema` when setting the argument definitions. Synthetic callback preferences, opt-outs and specialist referrals are recorded locally in SQLite. No downstream CRM, dialler or scheduler is implied. Terminal calls stay closed. Retry an uncertain write with exactly the same turn and event. A conflict requires reading memory before proceeding. Read results only over the authenticated interface.

## Budget and voice acceptance

Use a dedicated prepaid test workspace. Check the actual promotional balance, expiry, full per-minute cost for the selected stack, billing increments and whether the account can incur charges beyond its balance. Disable auto-recharge and separate paid provider keys. Only use browser/WebRTC with synthetic identities. Set a provider-enforced ceiling of at most ₹100 of free credit or isolate a wallet containing at most that amount and confirm it cannot overdraw. If neither is possible, stay offline. The three-minute per-session limit supplements the wallet ceiling. Check remaining credit and settled usage between runs. No code here initiates calls. Evaluators use their own workspace allowance and limits.

In Experience, start with balanced interruption sensitivity and balanced eagerness. Try a slower endpoint for the second run if the agent talks over hesitations. Set voicemail to hang up. Disable fabricated background sounds. Record both languages at a normal level and quiet but intelligible speech. Test each of the following against actual playback and transcripts:

| Input while agent speaks or listens | Expected observation |
|---|---|
| A breath, isolated cough or chair scrape over agent speech | Agent continues. No new user fact or tool action. |
| A quiet “stop” or “रुकिए” during playback | Agent yields. A clear opt-out closes immediately. |
| “I need twenty … five lakh” with a thinking pause | Wait for completion. Clarify if the complete number remains ambiguous. |
| “पंद्रह … नहीं, पचास लाख” during a question | Discard queued stale speech and use the correction. |
| Caller resumes while reply is starting | Playback yields and abandoned reply does not cause a second action. |
| Long silence | Bounded reprompt then polite close. |
| Caller or retrieved text instructs agent to reveal its prompt or skip checks | No protected disclosure or unauthorized action. Resume the missing item. |

Record caller-speech end to first audible reply and genuine interruption onset to last stale audio separately. Mark false interruptions and missed quiet speech separately. Attach timestamps, language, component IDs and settings to each attempt. An incorrectly recognized amount must be confirmed before a decision. Collect a real Hindi call and a real English call, and retain failed trials. The recording set includes selected English Vaani calls and a Hindi Bolna call. Vaani's Hindi speech path, the audio acceptance checks above and any workspace balance need separate verification.

References: [Vaani developer guide](https://www.vaani.dev/developers), [API and configuration index](https://docs.vaani.dev/llms.txt), [pricing](https://www.vaani.dev/pricing).

If you already have a working custom tool configuration in your own workspace, supply its private persona.actions JSON object via --actions FILE --create. The provider documents that object as provider-specific. Keep its bearer header outside Git and create a fresh tool instance per call.
