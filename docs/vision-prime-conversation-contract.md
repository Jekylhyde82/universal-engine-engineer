# V.I.S.I.O.N. PRIME — intrinsic conversation coexistence

Status: approved user requirement; implementation and device testing pending. Preserve visual perception as VISION PRIME's sole domain. Conversation is a shared platform capability, not a second vision subsystem.

## Mandatory platform invariant
Every first-party interface that exposes VISION PRIME must support access to conversation without requiring the user to terminate an active, authorized visual session. Apply this requirement to mobile, desktop, web and future supported interfaces, with truthful platform-specific degradation. Users can independently start, pause, resume or stop vision and conversation. Never bypass OS permissions or app limits.

## Android native ChatGPT path
Use the installed ChatGPT app or its official web entry as the conversation endpoint. Provide an explicit Talk to ChatGPT action using a supported Android app launch mechanism with a browser fallback. The user starts voice and enables Background conversations in ChatGPT settings. VISION PRIME owns no microphone in this mode. Keep an authorized MediaProjection session in its foreground service while switching apps where Android permits. On projection termination release resources, display stopped status, and request fresh consent before resuming. Never claim that ChatGPT receives VISION PRIME frames: native ChatGPT screen sharing is a distinct feature and concurrent projection is not assumed to work. Show separate capture and conversation statuses; native ChatGPT voice status is unknown unless confirmed by the user or a documented interface.

## Embedded future path
Use a documented OpenAI Realtime API integration for in-app speech and supported image input, with one microphone owner, bounded frame sampling, explicit consent for external image transmission, short-lived client credentials issued by a trusted backend, interruption handling and captions. This is separately billed API access, not the consumer ChatGPT subscription or its conversation history. Keep the native ChatGPT path available without requiring API credentials. No private app endpoints, transcript scraping or hidden recording.

## Shared interfaces
JABBERON: conversational lifecycle and audio routing. OmniLink: connection lifecycle and capability negotiation. VISION PRIME: consent-bound frame acquisition and delivery. OMNISIGHT PRIME: downstream interpretation. EB9 PRIME: only explicitly authorized context persistence. Common UI: Talk, Pause vision, Resume vision, Stop vision, visible capture status, and explicit external sharing status. Use one microphone owner; do not restart a revoked capture automatically. No raw frames or transcripts in diagnostic logs by default.

## Acceptance gates
1. Start native ChatGPT background voice, open VISION PRIME, grant capture permission, and exchange spoken turns while capture runs.
2. Switch apps and rotate display; verify truthful capture and conversation states, no unnecessary interruption, and bounded memory.
3. Pause vision independently of conversation; stop vision and verify frame production ceases.
4. Revoke capture or lock screen; verify resource cleanup and renewed consent requirement.
5. Test Bluetooth headset, microphone ownership and audio interruption recovery.
6. Test network loss; reconnect supported transport without silently restarting capture or fabricating live frames.
7. Verify sensitive and protected content remains protected and external image transmission is opt-in.
8. Verify no API key is embedded, no API charge is incurred by native-app launch, and embedded API failures leave a usable native-app fallback.
9. Run on supported devices and record actual latency, power, memory, frame drops and voice continuity; do not mark production-ready until evidence passes.

References: https://help.openai.com/en/articles/20001274-chatgpt-voice ; https://developer.android.com/media/grow/media-projection ; https://developer.android.com/media/platform/sharing-audio-input ; https://platform.openai.com/docs/guides/realtime .
