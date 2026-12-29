---
title: Cursor tried to set my MacBook’s clock back a year
description: Cursor’s proposed fix for an API problem reminded me of a 200-line if statement I wrote at my first software job.
show_description: false
date: 2025-03-21
tags: LinkedIn
draft: false
---

My worst Cursor hallucination so far...Cursor just tried to forcefully set my Macbook's clock to 2024. 🙄

<!--more-->

AI coding with Cursor sometimes makes me nostalgic for Young Charles. Let me tell you a story about Young Charles: he got let go from his first software job, after writing a 200-line if statement. I forget the details, but will never forget my horrified manager's face (sorry Hans, for some reason we lost touch after this).

Hopefully, I've become a better coder over the past 20 years, and I'm confident AI will grow up much faster than I did. But for now, just imagine entrusting production level software to second-year-university Charles. No. 🙅‍♀️

There are too many things wrong with this reasoning to explain them all, but I'll try:\
1\. Obviously, it's 2025, not 2024.\
2\. There's no way the API would return ALL records if you selected dates in the future, any sane API would return 0.\
3\. It's checking my local system clock, not the server date. My local clock being off would have nothing to do with the server's date.\
4\. In what world do you ever manually set your clock??\
5\. Why would my clock be \*exactly\* one year off?

So eager and full of energy though, just like young Charles, Cursor thought it had a brilliant fix. In that sense, I do really enjoy working with Cursor for the most part. But seriously sometimes it does stuff that makes me wtf.

![The terminal reports March 20, 2025, and the coding assistant proposes changing the computer’s date to 2024.](/blog/assets/linkedin/2025-03-21-7308697732829847552-1.jpg)

[Original post on LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7308697732829847552/)
