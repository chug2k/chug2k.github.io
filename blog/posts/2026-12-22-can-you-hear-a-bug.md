---
title: Can you hear a bug?
description: I turned my coding interview mistakes into music. My favorite one passes the test.
date: 2026-12-22
tags: Research
draft: false
---

Here's a coding interview question you can do with your eyes closed.

I gave two programs the same six stock prices. Both got the right answer, a $7 profit. One has a bug. Can you hear which one?

[Listen to the two stock programs and check your guess](/coda/embed.html?demo=stock)

<!--more-->

I recently did some interview prep and kept a log of the mistakes I made. I highly recommend doing this if you're feeling a little too good about yourself.

One of my entries was `lowest_seen = 0`.

The problem is to buy a share on one day and sell it on a later day. As you go through the prices, you remember the cheapest price you've seen so far.

Here are the prices I used for that little tune.

```
Day       1   2   3   4   5   6
Price    $4  $0  $3  $7  $1  $3
```

At the end of day one, my program had already penciled in a $4 profit. I'd bought the stock for free before the stock market opened, apparently.

Then something very convenient happened. On day two the stock actually **was** free. By day four, both programs had a best profit of $7. That's why the two notes in B come back together. I think that's my favorite part.

# How I got here

In [my last post](/blog/2026-12-21-predictive-change-cost-forecasting/) I said nobody's reading the code anymore. I find this a little scary. I still want to know what the hell the computer is doing.

So I started wondering what a programming language would look like if the computer wrote it and the human's only job was to review the diff. At one point we seriously entertained the idea that the language should be a poem.

Then I thought about how quickly I can tell when someone hits a wrong note. I couldn't tell you **what** note they should have played. I just know to look up.

I wanted that.

We built a little thing called [Coda](/coda/). For the stock example, one voice follows a working solution. The other follows mine. When the values we're watching disagree, Coda moves my voice a semitone away. When they agree again, the two voices play the same note.

The first version did something funny. No matter where I screwed up, it always screwed up the ending. Which is a pretty elaborate way of making a red X.

I did want to keep one kind of bad ending, though.

# My entire test case is one character

```
)
```

It's the problem where you check whether the parentheses match. A closing parenthesis needs an opening one. The correct answer here is `False`. I tried to look at the top of an empty stack.

[Hear the difference between returning False and crashing](/coda/embed.html?demo=crash)

I love that it just leaves you hanging.

# What should a better algorithm sound like?

I went back and forth on this. If I came up with a really clever solution, surely I'd earned a more elaborate arrangement. On the other hand, the whole point of the clever solution was to do less work.

So here's the same stock problem again. Both versions are correct. One tries every possible pair of days. The other just keeps track of the lowest price so far.

[Compare the two correct ways to earn $7](/coda/embed.html?demo=work)

I ended up liking fewer notes that ring together. The little repeated plucks come from counting how often Python goes back to a line it's already visited. It's a crude measure. I can hide an awful lot of work inside one call to `sorted()`.

There's a much bigger catch, of course. To make the wrong note, I had to tell the computer what to listen for. Two perfectly good algorithms can have wildly different intermediate steps. If you paste in a completely different solution, Coda can compare the answers, or you can put `listen(actual, expected)` wherever you have a hunch.

What I'd like to find out is whether, after hearing a program a few times, I could hear a change in a new version and know where to start reading.

Anyway, [try building one yourself](/coda/). You get three lines to fill in, two choices per line, and unlimited attempts. The first problem is to add 2, 3 and 4.

It turns out zero is a perfectly good place to start. Sometimes.
