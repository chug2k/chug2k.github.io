---
title: What is an agent?
description: Who starts the work? Who decides what happens next? Try the same vending machine three ways. Then give an account manager forty fictional accounts, advance the clock, and watch which ones it leaves alone.
date: 2026-11-25
draft: false
---

<!-- passage: opening-01 -->
Contents

<!-- passage: headline -->
What is an agent?

<!-- passage: standfirst -->
Most people can't tell an "agent" apart from a clever request to a chatbot. The line is real, and it's not about how many steps something takes. It's about who's holding the steering wheel — and whether anyone's even in the car.

<!-- passage: judgment-01 -->
Tasks, tools and judgment

<!-- passage: judgment-02 -->
"Summarize this" is not an agent.

<!-- passage: judgment-03 -->
Ask a chatbot to summarize an email thread and it reads, writes, done. One call. No decisions, no tools, nobody to manage. That's a **task**. It's useful — most of what we do with these models is tasks — but it's a vending machine. Coin in, snack out.

<!-- passage: judgment-04 -->
The word "agent" gets thrown at anything that takes more than one step, which is where the muddle starts. Multi-step isn't the dividing line. A recipe has many steps and isn't an agent. The real axis is **how much judgment lives between the trigger and the action**, and crucially, who pulls the trigger.

<!-- passage: judgment-05 -->
Task

<!-- passage: judgment-06 -->
**You prompt → one answer.**

<!-- passage: judgment-07 -->
"Summarize this." Zero decisions. The vending machine.

<!-- passage: judgment-08 -->
Multi-step (reactive)

<!-- passage: judgment-09 -->
**You prompt → it loops with tools → it stops and waits.**

<!-- passage: judgment-10 -->
"Research the best pickleball shoes under $120." It searches, reads, searches again, decides when it has enough. Genuinely agentic behavior — but it's asleep until you poke it. Still a vending machine, just a smart one.

<!-- passage: judgment-11 -->
Managed agent

<!-- passage: judgment-12 -->
**Something else prompts it → it decides whether to even act.**

<!-- passage: judgment-13 -->
A clock ticks. A webhook fires. A condition changes. It wakes up, looks at the world, and most of the time decides to do nothing — and that choice to stay quiet is the agentic part. Now you're not driving. You're supervising.

<!-- passage: judgment-14 -->
That third row is the leap. The thing that makes it feel like an agent isn't the loop — it's that no human typed a prompt to start it. It has a job, and it shows up to do it.

<!-- passage: vending-01 -->
Vending and driving

<!-- passage: vending-02 -->
Vending machines and self-driving cars

<!-- passage: vending-03 -->
At the vending machine, start by putting in a coin and picking a drink. In the car, you have one errand across six levels of automation. Go get ice cream. Try both and watch who starts the work, who makes the decisions, and who has to take over.

<!-- passage: vending-04 -->
Watch the three vending machines in 22 seconds

<!-- passage: vending-05 -->
First you put in a coin and choose cola. Next you put in a coin and the clock helps the machine choose coffee. Finally the machine watches on its own. It sends water when the day gets warm and waits when the glass is still half full.

<!-- passage: senses-01 -->
What the machine can sense

<!-- passage: senses-02 -->
An agent is only as smart as its senses.

<!-- passage: senses-03 -->
That clock in the corner of the LCD wasn't decoration — it's the one and only thing the vending machine can perceive. The model can be brilliant, the loop can be tight, but at level 3 it's reasoning about a single sensor: the time. That's why even the agent version still feels a little thin. It only knows what hour it is.

<!-- passage: senses-04 -->
Now imagine you bolt on more. Same model. Same loop. Same dispenser. The only thing that changes is what it can look at:

<!-- passage: senses-05 -->
+ Weather

<!-- passage: senses-06 -->
**95°F outside, AC just kicked off.**

<!-- passage: senses-07 -->
Cold drinks float to the top. A hot day reads differently than the calendar saying "3 PM" — neither sensor on its own gets it right.

<!-- passage: senses-08 -->
+ Calendar

<!-- passage: senses-09 -->
**Sales call in 90 seconds.**

<!-- passage: senses-10 -->
Suggests something portable, no foam, nothing it'll spend the next minute pouring. The clock alone says "3 PM, fine." The calendar says "you're about to be on camera."

<!-- passage: senses-11 -->
+ Badge tap

<!-- passage: senses-12 -->
**It's you again — third visit today.**

<!-- passage: senses-13 -->
Recognizes you, remembers the two coffees, doesn't push a third. Personalization isn't a feature, it's a sensor with memory attached.

<!-- passage: senses-14 -->
+ Inventory

<!-- passage: senses-15 -->
**Iced coffee just ran out.**

<!-- passage: senses-16 -->
Doesn't recommend what it can't dispense. Embarrassingly basic — also the kind of thing that distinguishes a working agent from a demo.

<!-- passage: senses-17 -->
The model thinks. The sensors give it something to think about.

<!-- passage: senses-18 -->
This generalizes, and it's the half of agent-building everyone underestimates. The account manager later in the lesson watches renewal dates, account health, company news, and job changes. Same pattern. The clock isn't the only sensor — the clock is just the cheapest one everyone starts with.

<!-- passage: senses-19 -->
So before you ask what should the agent do, ask **what does it need to see**. Half the work of a useful agent lives in that question, and most failed agent demos fail there — not in the reasoning, in the perception.

<!-- passage: field-notes-01 -->
The Reddit quiz

<!-- passage: field-notes-02 -->
The Reddit quiz

<!-- passage: field-notes-03 -->
Ask a room full of enthusiastic users what they do with AI agents and almost everyone answers with chatbot use cases — brilliantly used, but chatbots. It's not a dumb mistake. The line is subtle, and people keep catching themselves mid-sentence. Three real ones, lightly edited:

<!-- passage: field-notes-04 -->
"Apparently myself (and many others) misunderstood the difference between a Chatbot and an 'Agent'. A chatbot has access to a data source and responds to prompts whereas an agent takes action on your behalf."

<!-- passage: field-notes-05 -->
— u/Philobus · then described a pure chatbot use case two sentences later

<!-- passage: field-notes-06 -->
"90% of people in these comments don't know what an AI Agent is."

<!-- passage: field-notes-07 -->
— u/wilsonifl · roughly correct

<!-- passage: field-notes-08 -->
"They'll say this model's agentic.. and it's just like a web search tool. So people think normal LLMs are agentic and have no clue otherwise, because it's advertised that way everywhere by major AI companies."

<!-- passage: field-notes-09 -->
— u/Jogdoffondaplg2ce · the actual root cause

<!-- passage: field-notes-10 -->
So before the theory, a gut check. Here are real things real people said they use AI for. For each one, make the call: is it an **agent** — something that takes action on your behalf, on its own — or just a very good **chatbot** you act on yourself?

<!-- passage: field-notes-11 -->
The split you just felt — most of them are chatbots — is the whole point. Genuinely useful, genuinely not agents. An agent is the rare one that does something in the world without you driving each step. Now the theory will actually stick.

<!-- passage: responsibilities-01 -->
How the account manager decides

<!-- passage: responsibilities-06 -->
Renewals. It checks the renewal date and the health of the account before deciding whether to reach out.

<!-- passage: responsibilities-09 -->
Support. A routine ticket goes to the right team. A ticket from an account about to renew can also trigger a personal follow-up.

<!-- passage: responsibilities-12 -->
Discounts. It can grant a small discount on its own. A bigger exception comes to you with a draft and a reason.

<!-- passage: simulation-01 -->
Run an account manager

<!-- passage: simulation-02 -->
Run an account manager

<!-- passage: simulation-03 -->
Give the account manager forty fictional accounts. Advance a day to see what changed, what it handled, and what it needs you to approve.

<!-- passage: simulation-04 -->
Run a month to see how often it checks an account and decides to leave it alone.

<!-- passage: takeaway-03 -->
Give an agent a job, the information it needs, and a clear point where it has to ask you. In this simulation, leaving most accounts alone is part of doing the job.

<!-- passage: closing-01 -->
Original May edition

<!-- passage: closing-02 -->
Driving and access requests (July edition)

<!-- passage: closing-03 -->
Three-week course guide
