---
title: How many numbers does it take to explain a straight line?
description: Anthropic thanked three human reviewers for its post on Opus 5.5 costs, and I still can’t get past the arithmetic examples.
show_description: false
date: 2026-09-23
tags: LinkedIn
draft: false
---

Anthropic's latest blog posts calls out three human reviewers...and it's still slop - and honestly, I'd rather name it than hide it: this is a prompt dressed up in a non-load-bearing costume.

<!--more-->

\> With thanks to Michael Segner, Kacie Jenkins and Molly Vorwerck for their reviews.

[https://lnkd.in/gG2aCRQs](https://claude.com/blog/what-a-task-costs-on-opus-5-5)

There are formatting errors in the doc, but aside from that, it's impossible to understand. The clearest example to me is how the bots choose random, non-human-friendly numbers.

\> Every turn resends the whole context, so a turn costs more as the context grows, even with a warm cache. At 20K tokens of context a turn's cache read costs about $0.004 on Opus 5.5. At 150K it costs about $0.03, and 30 turns at that size spend $0.90 on reads alone. The same 30 turns at 20K cost about $0.12. On Claude 4.6 and later models a bigger context window doesn't change the price per token, so the cost comes entirely from resending the conversation.

To illustrate a point, we have $0.004 against $0.03, 150k, 30, $0.90, 20k, $0.12, and so on. It's weird to throw out so many numbers - which aren't numbers humans would pick - it's not choosing $1, or 10 turns, or 100k of context, but 30, 20, and ... $0.12.  (The point is that the thing just scales linearly.)

I realize Anthropic is probably busy but this makes me sad.

\> Let’s say a task starts with 20K tokens of context and grows to 120K as the model reads files and tool results. At 40 turns, the average turn sends about 70K tokens. That's about 2.8M input tokens for the task, though the conversation never grew past 120K. With 90% read from cache, the input costs about $1.62. The same task in 25 turns processes about 1.75M tokens and costs about $1.02 in input.

\> A turn costs more than the tokens it adds, because it resends everything before it. So the cheapest turn is the one you don't need.

Agh. The worst blog post is the one you didn't read, [Addy Osmani](https://www.linkedin.com/in/addyosmani/)

[Original post on LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7508406770856476672/)
