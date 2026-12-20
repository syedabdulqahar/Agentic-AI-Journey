# CLI Chatbot Architecture

```text
main()                          stream_reply()                 Server (LLM)
  │                                  │                              │
  │ 1. input() → user query          │                              │
  │ 2. history - user msg add        │                              │
  │ 3. await stream_reply() ───────► │                              │
  │    (main will wait here )        │ 4. body + headers            │
  │                                  │ 5. POST send  ──────────────►│
  │                                  │                              │ model starts
  │                                  │ ◄──── "data: {token}" ───────│
  │                                  │ 6. token print + save        │
  │                                  │ ◄──── "data: {token}" ───────│
  │                                  │ 6. token print + save        │
  │                                  │ ◄──── "data: [DONE]" ────────│
  │ ◄───── return (text, usage) ──── │                              │
  │ 7. assistant msg in  history     │                              │
  │ 8. history trim, cost log        │                              │
  │ 9. loop                          │                              │
```

# Pseudo Code

```text

  CONSTANTS AND SETTINGS
    load settings from the .env file
    API_KEY    = read LLM_API_KEY
    BASE_URL   = read LLM_BASE_URL
    MODEL      = read LLM_MODEL
    PRICE_IN   = read PRICE_PER_1K_INPUT as a decimal number, default 0
    PRICE_OUT  = read PRICE_PER_1K_OUTPUT as a decimal number, default 0
    MAX_HISTORY = 20

LOGGING SETUP
    send all log messages to the file "chat.log"
    only record INFO level and above
    each line shows: time, level, message
    create a logger named "chatbot"

DATA STRUCTURES
    Message:
        role     (text: "user" or "assistant")
        content  (text: the message itself)

    ChatState:
        history     (empty list of Messages)
        total_cost  (starts at 0.0)

FUNCTION stream_reply(client, state)
    build the request body:
        model    = MODEL
        messages = every Message in state.history, converted to {role, content}
        stream   = true
        ask the provider to include token usage in the response

    build the headers:
        Authorization = "Bearer " + API_KEY

    create an empty list called parts
    usage = nothing

    send a POST request to BASE_URL + "/chat/completions" with headers and body, in streaming mode

    if the status code is not 200:
        read the error text
        stop and report an error containing the status code and error text

    for each line in the response:
        if the line does not start with "data: ":
            skip it
        remove the "data: " prefix to get the payload

        if payload is "[DONE]":
            stop reading

        convert payload from JSON text into a dictionary called chunk

        if chunk has a "usage" field:
            usage = that field

        get the list "choices" from chunk (empty list if missing)
        if choices is not empty:
            token = the text in choices[0].delta.content (may be missing)
            if token exists:
                print token on the same line, without a newline, and flush it
                add token to parts

    print a newline
    return (join all parts into one text, usage)

FUNCTION main()
    print the chatbot title banner

    if API_KEY is missing:
        print "LLM_API_KEY NOT FOUND."
        exit with error code 1

    create a new ChatState
    print "type 'quit' to exit"

    create an HTTP client with a 60 second timeout

    repeat forever:
        read a line from the user, remove extra spaces
        show the prompt "-> YOU : "

        if the line is "quit" or "exit" (any letter case):
            stop the loop

        if the line is empty:
            go back to the start of the loop

        add a user Message with this text to state.history
        print "-> BOT : " without a newline

        try:
            reply, usage = call stream_reply(client, state)
        if a timeout happens:
            print a timeout message
            remove the last item from state.history
            go back to the start of the loop
        if any other error happens:
            log the error
            print the error message
            remove the last item from state.history
            go back to the start of the loop

        add an assistant Message with reply to state.history
        keep only the last MAX_HISTORY items in state.history

        if usage is available:
            t_in  = prompt_tokens from usage (default 0)
            t_out = completion_tokens from usage (default 0)
            cost  = (t_in / 1000) * PRICE_IN + (t_out / 1000) * PRICE_OUT
            add cost to state.total_cost
            log tokens in, tokens out, cost, and running total
        else:
            log a warning that usage data was not received

    print "Bye! Total estimated cost: $" + total_cost (6 decimal places)

PROGRAM START
    if this file is being run directly:
        run main()


```

# Learnt the format of data as a response from LLM both (Asynchronously and Synchronously) <br>

#Asynchronous Format of Data

```text


data: {"choices":[{"index":0,"delta":{"role":"assistant","content":"Python"},"finish_reason":null}]}

data: {"choices":[{"index":0,"delta":{"content":" ek"},"finish_reason":null}]}

data: {"choices":[{"index":0,"delta":{"content":" language"},"finish_reason":null}]}

data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}],"usage":{...}}

data: [DONE]

```

Synchronous Data

```text
{
  "id": "chatcmpl-123",
  "model": "gpt-4o-mini",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Python ek programming language hai."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 12,
    "completion_tokens": 9,
    "total_tokens": 21
  }
}

```
