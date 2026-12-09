import json
import streamlit as st
import streamlit.components.v1 as components


def voice_input_button(target_label="Enter a topic", height=60, listen_seconds=28):
    """
    Renders a microphone button using the browser's built-in Web Speech API.

    Speech is written LIVE into the Streamlit text_input, including interim
    results while the user is still speaking.

    Works in Chrome/Edge. No API key or extra pip install is required.
    """

    target_label_js = json.dumps(target_label)
    listen_seconds_js = json.dumps(listen_seconds)

    html_code = f"""
    <div style="
        font-family: sans-serif;
        overflow: hidden;
        height: 52px;
    ">
        <button
            id="micBtn"
            title="Click to speak (listens for {listen_seconds}s)"
            style="
                background: linear-gradient(135deg, #A78BFA, #7C3AED);
                color: white;
                border: none;
                border-radius: 50%;
                width: 44px;
                height: 44px;
                font-size: 18px;
                cursor: pointer;
                box-shadow: 0 2px 6px rgba(124,58,237,0.35);
                transition: box-shadow 0.2s, transform 0.2s;
                padding: 0;
                margin: 0;
            "
        >
            🎤
        </button>

        <div
            id="micResult"
            style="
                display: none;
                margin-top: 4px;
                font-size: 12px;
                color: #666;
            "
        ></div>
    </div>

    <style>
        html, body {{
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            background: transparent !important;
        }}

        #micBtn.listening {{
            animation: micPulse 1s infinite;
            background: linear-gradient(
                135deg,
                #F87171,
                #DC2626
            ) !important;
        }}

        #micBtn:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
        }}

        @keyframes micPulse {{
            0% {{
                box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.5);
            }}

            70% {{
                box-shadow: 0 0 0 10px rgba(220, 38, 38, 0);
            }}

            100% {{
                box-shadow: 0 0 0 0 rgba(220, 38, 38, 0);
            }}
        }}
    </style>

    <script>
        (() => {{
            const TARGET_LABEL = {target_label_js};
            const LISTEN_MS = {listen_seconds_js} * 1000;

            const micBtn = document.getElementById("micBtn");
            const micResult = document.getElementById("micResult");

            const SpeechRecognition =
                window.SpeechRecognition ||
                window.webkitSpeechRecognition;

            let recognition = null;

            let finalTranscript = "";
            let isListening = false;
            let shouldContinue = false;

            let listenStartedAt = 0;
            let stopTimer = null;


            /*
             * Find the Streamlit text input and update it.
             */
            function fillParentTextInput(labelText, value) {{
                try {{
                    const parentWin = window.parent;
                    const parentDoc = parentWin.document;

                    const labels = parentDoc.querySelectorAll(
                        '[data-testid="stWidgetLabel"]'
                    );

                    for (const label of labels) {{

                        if (label.innerText.trim() !== labelText) {{
                            continue;
                        }}

                        const container =
                            label.closest('[data-testid="stTextInput"]') ||
                            label.parentElement?.parentElement;

                        const input = container
                            ? container.querySelector("input")
                            : null;

                        if (!input) {{
                            continue;
                        }}

                        const descriptor =
                            Object.getOwnPropertyDescriptor(
                                parentWin.HTMLInputElement.prototype,
                                "value"
                            );

                        if (!descriptor || !descriptor.set) {{
                            return false;
                        }}

                        /*
                         * Use the native setter so React/Streamlit
                         * knows that the value changed.
                         */
                        descriptor.set.call(input, value);

                        input.dispatchEvent(
                            new Event("input", {{
                                bubbles: true
                            }})
                        );

                        input.dispatchEvent(
                            new Event("change", {{
                                bubbles: true
                            }})
                        );

                        return true;
                    }}

                }} catch (err) {{
                    console.error(
                        "Voice fill error:",
                        err
                    );
                }}

                return false;
            }}


            /*
             * Update Streamlit immediately with:
             *
             * finalized words + currently spoken/interim words
             */
            function updateLiveText(interimTranscript = "") {{

                const liveText = (
                    finalTranscript + interimTranscript
                )
                    .replace(/\\s+/g, " ")
                    .trim();

                if (!liveText) {{
                    return;
                }}

                fillParentTextInput(
                    TARGET_LABEL,
                    liveText
                );
            }}


            function clearStopTimer() {{

                if (stopTimer !== null) {{
                    clearTimeout(stopTimer);
                    stopTimer = null;
                }}
            }}


            function stopListening() {{

                shouldContinue = false;
                isListening = false;

                clearStopTimer();

                micBtn.classList.remove("listening");

                if (recognition) {{
                    try {{
                        recognition.stop();
                    }} catch (err) {{
                        console.debug(
                            "Recognition stop:",
                            err
                        );
                    }}
                }}
            }}


            function scheduleStopTimer() {{

                clearStopTimer();

                const elapsed =
                    Date.now() - listenStartedAt;

                const remaining =
                    Math.max(
                        0,
                        LISTEN_MS - elapsed
                    );

                stopTimer = setTimeout(
                    stopListening,
                    remaining
                );
            }}


            /*
             * Browser does not support Web Speech API.
             */
            if (!SpeechRecognition) {{

                micBtn.disabled = true;

                micBtn.title =
                    "Voice input is not supported in this browser. " +
                    "Try Chrome or Edge.";

                return;
            }}


            recognition = new SpeechRecognition();

            recognition.lang = "en-US";

            /*
             * Keep listening through pauses.
             */
            recognition.continuous = true;

            /*
             * IMPORTANT:
             *
             * true means we receive interim results while the
             * user is still speaking.
             */
            recognition.interimResults = true;

            recognition.maxAlternatives = 1;


            /*
             * ONE result handler.
             *
             * This is what performs live typing.
             */
            recognition.onresult = (event) => {{

                let interimTranscript = "";

                for (
                    let i = event.resultIndex;
                    i < event.results.length;
                    i++
                ) {{

                    const result = event.results[i];

                    if (!result || !result[0]) {{
                        continue;
                    }}

                    const text =
                        result[0].transcript || "";

                    if (result.isFinal) {{

                        finalTranscript += text + " ";

                    }} else {{

                        interimTranscript += text;
                    }}
                }}


                /*
                 * LIVE UPDATE
                 *
                 * The text field is updated even before the
                 * browser has finalized the sentence.
                 */
                updateLiveText(
                    interimTranscript
                );


                /*
                 * Don't display this separately because it can
                 * make the iframe taller and cause a scrollbar.
                 */
                micResult.textContent =
                    finalTranscript.trim() ||
                    interimTranscript.trim();
            }};


            recognition.onstart = () => {{

                isListening = true;

                micBtn.classList.add("listening");

                scheduleStopTimer();
            }};


            recognition.onerror = (event) => {{

                console.error(
                    "Speech recognition error:",
                    event.error
                );

                /*
                 * Permission errors should stop completely.
                 */
                if (
                    event.error === "not-allowed" ||
                    event.error === "service-not-allowed"
                ) {{

                    shouldContinue = false;
                    isListening = false;

                    micBtn.classList.remove(
                        "listening"
                    );
                }}
            }};


            recognition.onend = () => {{

                isListening = false;

                micBtn.classList.remove(
                    "listening"
                );

                clearStopTimer();


                const elapsed =
                    Date.now() - listenStartedAt;


                /*
                 * Chrome sometimes ends SpeechRecognition
                 * automatically after a short pause.
                 *
                 * Restart it while our listening period is
                 * still active.
                 */
                if (
                    shouldContinue &&
                    elapsed < LISTEN_MS
                ) {{

                    setTimeout(() => {{

                        if (
                            !shouldContinue ||
                            Date.now() -
                                listenStartedAt >=
                                LISTEN_MS
                        ) {{
                            return;
                        }}

                        try {{
                            recognition.start();
                        }} catch (err) {{
                            console.debug(
                                "Recognition restart:",
                                err
                            );
                        }}

                    }}, 100);

                    return;
                }}


                /*
                 * Listening period is finished.
                 */
                shouldContinue = false;


                const transcript =
                    finalTranscript
                        .replace(/\\s+/g, " ")
                        .trim();


                if (!transcript) {{
                    return;
                }}


                /*
                 * Make sure the final value in Streamlit
                 * contains only finalized speech.
                 */
                const filled =
                    fillParentTextInput(
                        TARGET_LABEL,
                        transcript
                    );


                /*
                 * Fallback if direct DOM access doesn't work.
                 */
                if (!filled) {{

                    const encoded =
                        encodeURIComponent(
                            transcript
                        );

                    const currentUrl =
                        new URL(
                            window.location.href
                        );

                    currentUrl.searchParams.set(
                        "voice_topic",
                        encoded
                    );


                    micResult.style.display =
                        "block";

                    micResult.innerHTML =
                        '<a href="' +
                        currentUrl.toString() +
                        '" target="_top" style="' +
                        'display:inline-block;' +
                        'padding:6px 12px;' +
                        'border-radius:10px;' +
                        'background:#7C3AED;' +
                        'color:white;' +
                        'text-decoration:none;' +
                        'font-size:12px;' +
                        'font-weight:600;">' +
                        'Use this topic: "' +
                        transcript +
                        '"' +
                        "</a>";
                }}
            }};


            /*
             * Microphone button.
             */
            micBtn.addEventListener(
                "click",
                () => {{

                    /*
                     * Clicking while listening stops it.
                     */
                    if (
                        isListening ||
                        shouldContinue
                    ) {{
                        stopListening();
                        return;
                    }}


                    /*
                     * Start a completely new transcript.
                     */
                    finalTranscript = "";

                    shouldContinue = true;

                    listenStartedAt =
                        Date.now();


                    micResult.textContent =
                        "";


                    try {{

                        recognition.start();

                    }} catch (err) {{

                        console.error(
                            "Mic start error:",
                            err
                        );

                        shouldContinue = false;
                        isListening = false;

                        micBtn.classList.remove(
                            "listening"
                        );
                    }}
                }}
            );
        }})();
    </script>
    """

    # IMPORTANT:
    # scrolling=False prevents the white iframe scrollbar.
    components.html(
        html_code,
        height=height,
        scrolling=False,
    )


def consume_voice_topic():
    """
    Fallback path only.

    If direct DOM filling fails and the user clicks the
    "Use this topic" link, read the voice_topic query parameter,
    store it in Streamlit session state, and clear the URL.
    """

    params = st.query_params

    if "voice_topic" in params:
        voice_text = params["voice_topic"]

        st.session_state.home_topic = voice_text

        st.query_params.clear()

        return True

    return False
