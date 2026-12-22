---
title: Making Incompetence Audible
description: Two programs look at the same six stock prices and both make $7. Can you hear which one has a bug?
show_description: false
date: 2026-12-22
tags: Research
draft: false
excerpt: They say AI is destroying our ability to think. Well, I haven’t written a line of code by hand in over two years ([Boris Cherny](https://lexfridman.com/boris-cherny-katelyn-lesse-transcript/) has stopped, too), and so I found myself wondering if I could still write code, at all.\n\nI am a former spelling bee champion (school level, my winning word was *dentifrice*), and I was the first student to ever beat my 4th grade teacher at [Holey Cards](https://www.reddit.com/r/nostalgia/comments/uual8h/math_speed_test_cards_holey_cards/). Things went quickly downhill after middle school, but up until then, I was doing great.\n\nI was smart! Am I still smart?\n\nSo, to try and settle my raging insecurities, I asked Instinct to throw me some whiteboard coding questions. Let’s dust off the ol’ thinkeroo and John Henry this ish.\n\n[Listen to the two stock programs and check your guess](/coda/embed.html?demo=stock)\n\n<!--more-->
---

They say AI is destroying our ability to think. Well, I haven’t written a line of code by hand in over two years ([Boris Cherny](https://lexfridman.com/boris-cherny-katelyn-lesse-transcript/) has stopped, too), and so I found myself wondering if I could still write code, at all.

I am a former spelling bee champion (school level, my winning word was *dentifrice*), and I was the first student to ever beat my 4th grade teacher at [Holey Cards](https://www.reddit.com/r/nostalgia/comments/uual8h/math_speed_test_cards_holey_cards/). Things went quickly downhill after middle school, but up until then, I was doing great.

I was smart! Am I still smart?

[![Yellow addition Holey Card with a hole for each answer.](/blog/assets/holey-cards/addition.jpg)](https://www.holeycards.com/product-page/addition-card-0-9) [![Orange subtraction Holey Card with a hole for each answer.](/blog/assets/holey-cards/subtraction.jpg)](https://www.holeycards.com/product-page/subtraction-card-0-9) [![Blue multiplication Holey Card with a hole for each answer.](/blog/assets/holey-cards/multiplication.jpg)](https://www.holeycards.com/product-page/multiplication-card-0-9) [![Green division Holey Card with a hole for each answer.](/blog/assets/holey-cards/division.jpg)](https://www.holeycards.com/product-page/division-card-0-9)

*Photos from [Holey Cards](https://www.holeycards.com/).*

So, to try and settle my raging insecurities, I asked Instinct to throw me some whiteboard coding questions. Let’s dust off the ol’ thinkeroo and John Henry this ish.

Okay, so here’s one of the questions.

> You’re given a list of stock prices, one per day. You can buy one share and sell it on a later day. What’s the most money you can make? If you can’t make any money, return 0.

* `[1, 4, 2]` → **$3**. Buy at $1 on day one and sell at $4 on day two.
* `[7, 6, 4, 3, 1]` → **$0**. The price goes down every day. Stay out of it.
* `[4, 0, 3, 7, 1, 3]` → **$7**. Buy at $0 on day two and sell at $7 on day four.

I was able to get the brute force version that runs in O(n²). For every day I could buy, I tried every later day I could sell.

And I managed to get the flash of insight that got me to O(n). If I’m selling today, all I really need to know is the lowest price I’ve seen so far. So I can go through the list once, keeping track of the lowest price and the best profit.

But I was slightly off.

After you write a solution, you need to run a few loops by hand to see if you’ll get to the right answer.

I found it surprisingly annoying to sit there and evaluate my code against test cases manually. I wondered if there was an easier way.

Here’s what I’d written.

```python
def maxProfit(prices):
    if not prices:
        return 0
    lowest_seen = 0
    best = 0
    for price in prices:
        best = max(best, price - lowest_seen)
        lowest_seen = min(lowest_seen, price)
    return best
```

I had a bug, but it was too tempting to just ask AI to evaluate my answer (I don’t even have to write test cases). Of course, it was buggy.

Remember the stock that went down every day? I made $7.

I’d initialized `lowest_seen` to 0 instead of `prices[0]`, the first price on the list. So when the stock opened at $7 on day one, I’d already made $7. Apparently I’d bought it for free.

The funny thing is, on `[4, 0, 3, 7, 1, 3]` I get the right answer, $7. On day two the stock actually *was* free.

Be honest, did you understand that? Maybe you did, because I’m such a great writer, or because my mistake is so glaringly obvious and dumb. But anyway, I wondered how someone with no programming experience could also evaluate my code.

What if one could *hear* the answer, like a song?

# How I got here

It’s pretty obvious [nobody’s reading code anymore](/blog/2026-12-21-predictive-change-cost-forecasting/). It’s a little scary, but if you can’t beat ’em, join ’em. I’ve been sitting here pondering ways we could make diffs fun to read. I still read for fun sometimes, you know.

I thought about things we write that already have “grammar” rules, like Shakespeare’s iambic pentameter or Ye’s rhymes. When rappers rhyme a word with itself (e.g. in [*Father Stretch My Hands Pt. 1*](https://www.youtube.com/watch?v=wuO4_P_8p-Q)), it just sounds intuitively *off*. But when they make a great rhyme (*esophagus* / *sarcophagus*, *poopy-di scoop* / *scoop-diddy-whoop*), it sounds just so right. And it just feels so natural.

I went simpler, and thought hey, when I mess up a note in music, it just sounds wrong. I couldn’t tell you what note I should have played. I just know it wasn’t the right one.

So anyway, perhaps code should be like a beautiful symphony or rap anthem. Behold, my stock price solution, put to music. Can you tell which one’s mine?

[Which one is mine? Both make $7.](/coda/embed.html?demo=stock)

Of course mine is Take B. You can clearly hear something weird a few seconds in. I think that's pretty neat!

And look, there’s another type of error here in another program I wrote, like the idiot I am.

[Listen to the two versions of the matching parentheses program](/coda/embed.html?demo=missing)

Without me even explaining it, you might guess what the error is. I forgot to return the value at the end. The song leaves you hanging and it’s *just so natural and obvious*.

I’d saved the value in `valid` and forgotten to return it, so Python returned `None` (this is the matching parentheses program).

# What should a better algorithm sound like?

I went back and forth on this. If I came up with a really clever solution, surely I’d earned a more elaborate arrangement. On the other hand, the whole point of the clever solution was to do less work.

So here’s the same stock problem again. Both versions are correct. One runs in O(n²) and the other does it in one pass.

[Compare the two correct ways to earn $7](/coda/embed.html?demo=work)

I ended up liking fewer notes that ring together. The little repeated plucks come from counting how often Python goes back to a line it’s already visited. It’s a crude measure. I can hide an awful lot of work inside one call to `sorted()`.

I have a [vibecoded thing](/coda/#studio) that basically does try to convert Python into music, but it is a really niche use case. I went a little further and built a little tool inlined below that allows you to “compose” a song and hear the notes at each stage.

[Compose a song one line of Python at a time](/coda/embed.html?demo=compose)

I don’t think we can really use this to write complicated programs or anything but there’s something I really like about how we can design systems that tap into our “natural” talents. The great thing about using natural language to express programs is it’s just so much easier. Our brains are incredible. Let’s figure out ways to unleash them.
