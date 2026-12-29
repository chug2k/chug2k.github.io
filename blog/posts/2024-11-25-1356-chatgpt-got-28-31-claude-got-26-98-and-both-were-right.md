---
title: ChatGPT got 28.31, Claude got 26.98 and both were right
description: I read the Python to see why two models gave me different answers to a simple question about the average age of our customers.
show_description: false
date: 2024-11-25
tags: LinkedIn
draft: false
---

Why Programmers are Useful / ChatGPT vs Claude, Part 1.

With LLMs, it's important to trust but verify. My simple method is to ask two models and compare results, so I asked ChatGPT and Claude to calculate the average age of our customers at [CoderSchool (IT W21)](https://www.linkedin.com/school/coderschool/).

<!--more-->

ChatGPT 4o: 28.31.\
Claude Sonnet 3.5: 26.98.

This isn't just hallucination, because these were the results of running generated Python code against a CSV. Meatbags are still useful after all! And this meatbag realized that surprisingly, both answers are technically correct (the best kind of correct).

Claude used the age at time of purchase, whereas ChatGPT used the age of the customer as of today's date. Claude's is the more useful, but ChatGPT was isn't technically \*wrong\*.

I had to look at the code to realize what was going on, and had I not been able to understand the code, I would've been in a world of hurt with ChatGPT, as it led me down some crazy rabbit holes. I asked both models to explain why the answers were different, and their answers were perhaps the most telling.

Claude: "Actually, I believe my calculation of 26.98 is correct" - and then gave a few points, one which was precisely the fact it was using the deal's created date, not today's date.

ChatGPT: "The discrepancy between my analysis (28.31) and the other model’s result (26.98) could arise from several reasons" - and then gave many options, all of which sounded plausible but were not even remotely correct, and then revised its answer to 28.22 after trying to disregard the month (??).

tl;dr learn to program, it's still useful. But I for one welcome our AI overlords. Speaking of which, I have to attach a photo of myself for said overlords.

![A man in mirrored sunglasses and a striped shirt sits beside a small dog under white curtains.](/blog/assets/linkedin/2024-11-25-7266706302976831489-1.jpg)

[Original post on LinkedIn](https://www.linkedin.com/feed/update/urn:li:share:7266706302976831489/)
