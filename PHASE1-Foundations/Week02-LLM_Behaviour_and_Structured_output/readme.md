# LLM Behaviour and Structured Output

# Week : 02

```text

  Context Window           :  Total Token Limit for one converstation
                              for eg : claude haiku 5.5 have 1 million of context window

  Temperature              :  Randomness of the response from LLM or we can                         define it bny creativity of the model

  Token                    :  Token is the form of data that is
                              understandable by the model

  System vs User Prompt    :  System prompt are used before user prompt
                              System Prompt -> Altering the model behaviour
                              User Prompt -> Acknowledging the model's  behaviour model user can ask questions from the model - model will response the way user wanted the model to

  Prompt Structure         :  2 frameworks : 1. RACE - Role ,   Action ,
                                                Context , Expectation
                                             2. COSTAR - Context, Objective,
                                                Style, Tone, Audience, Response-Format
```

# Why Outputs Vary in LLMs

<b> Giving same prompt to 2 different models will result different result? why ? </b> <br>

Main reason of diverging outputs are as follow : <br>

- Random Choice : Model generate text on the basis of most likely token to appear next given the previous tokens, we can call it probability
  - Example : "Weather is soo \_\_\_" [ "hot" : 70% | "cold" : 50% and so on ]
    one major thing is ability of model to select the next token is based on thing called <b>Temperature</b> which select the randomness of selecting next token

- Temperature : is the API Parameter which tells model whether it needs to
  more creative or else it needs to generate consistent output
                Furthermore,
                It's range start from 0 to 1 (decimal)
                the more you increase temperature the more you tell the model to be creative
