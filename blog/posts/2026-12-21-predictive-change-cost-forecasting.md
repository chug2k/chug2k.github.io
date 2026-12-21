---
title: Predictive Change Cost Forecasting to measure software quality
description: Using Coding Agents to Assess Software Architecture
date: 2026-12-21
tags: Research
draft: false
---

Someone asked me a simple question the other day: "is the code my AI wrote well-written / well-architected?" I should be able to answer since I'm an experienced engineer (allegedly).

[![Figure 3. PCCF scores for 69 applications. Each dot represents one application. The geometric mean is 0.998 for 46 applications from experienced maintainers and 1.070 for 23 beginner-led applications.](/blog/assets/pccf/figure-3.png)](/blog/assets/pccf/figure-3.png)

<!--more-->

You can have a bunch of unit tests, but that doesn't tell you much about the architecture. Back in the day, writing testable code was a good sign, but that doesn't mean much today.

I think the answer is increasingly just "it doesn't matter". Thorsten Ball has been quite consistent on this. Nobody's reading the code. And I think it makes sense; nobody reads the bytecode / assembly / 1010101 anymore either, yet software inexorably marches on.

But still, I thought it was an interesting question to ponder. And I also wanted to try and write a research paper, because ... well, I think everyone can do everything now. Now, fresh off the press, I present: <https://lnkd.in/gPN_zVFm>.

Small note: I was really surprised how terrible a partner that Codex/Claude was for writing the actual paper. Most of the time, I felt the agents were actively working against my interests. "Sorry, I was leading with the caveats again" was a common refrain. They were a thousand times happier to point out shortcomings in the data than to try and point out a possible conclusion, and also continuously would make strange decisions that ended up in my results being invalid. I probably re-ran the experiments a hundred times, without exaggeration. At the risk of sounding paranoid, I wonder if LLMS are tuned to be adversarial in research. I don't remember ever having this experience while coding.

[Read the paper in Research →](/research/token-debt/)
