---
title: What Facebook likes taught me about coding agents
description: An occasionally fuzzy like count got me thinking about how much unpredictability I can live with in an AI code review.
show_description: false
date: 2026-09-17
tags: LinkedIn
draft: false
---

It blew my mind when someone first told me Facebook's like count was not guaranteed to be correct. Instead, it was something called "eventual consistency": things would eventually catch up, but at an instant, maybe you see 15,108 likes, or maybe you see 15,105. This bit of "fuzziness" made things way faster - useful when a billion people are smashing "like" all the time. (My "Mobile Uploads 2011 pt. 2" photo album never ran into this scaling issue, sadly.)

<!--more-->

I think about this when designing Agentic systems. It's not about getting the exact number every time - I'm seeing the key challenge to be understanding the tradeoffs of occasionally foregoing some determinism and embracing chaos.

One of my first examples is a code review. Claude's built-in /code-review is too generic and hence there's too much unhelpful chaos.  But building a system where you check everything step by step to get deterministic results - code review from humans never really worked that way anyhow.

I think one of the biggest mistakes is not letting go of old paradigms. You can't write distributed systems the same way you write (undistributed?? what's the word here) systems. You can't write agentic software the same way you wrote calculator software, either.

[Original post on LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7506251779311947776/)
