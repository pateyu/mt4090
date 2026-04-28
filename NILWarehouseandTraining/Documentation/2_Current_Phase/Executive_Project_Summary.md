# Executive Summary: The "Miner Trailblazers" College Basketball Project

## 1. The Core Goal
In the modern era of College Basketball, athletes can now be legally paid through "Name, Image, and Likeness" (NIL) deals. 
Our massive goal is to build an Artificial Intelligence system capable of spotting "hidden gems"—athletes who are performing incredibly well on the court but aren't getting the fame or financial deals they deserve. By identifying these undervalued players, we can predict who is mostly likely to be unhappy and enter the **Transfer Portal** seeking a better situation.

## 2. What We Have Built So Far
To make our AI smart, it first needs to read a staggering amount of data. 

We successfully built an automated pipeline (a "data warehouse") that essentially acts as a super-powered researcher. In a matter of seconds, it automatically:
* Downloads the advanced basketball statistics for all ~10,000 active Division 1 players.
* Checks the Win/Loss records of every single college team.
* Scans Wikipedia and global news networks to measure exactly how "famous" or talked-about each athlete is.
* Compares all of this against a baseline subset of known, real-world financial NIL deals.

## 3. The Roadblock We Hit
When we asked the AI to predict the *exact dollar amount* an athlete should be currently making, it failed. 

**Why did it fail?** Because of privacy laws, the massive financial databases we rely on (like Dryad) are heavily anonymized. Instead of telling us "John Smith makes $50,000," the database only tells us "A random Freshman on a Power-5 team makes $50,000." 

Because the AI couldn't link specific names to specific dollar amounts, asking it to perfectly predict a player's exact contract value became impossible. It was essentially trying to draw a clear map through incredibly blurry fog. 

## 4. How We Are Moving Forward
In the data world, when predicting a precise number (like a dollar amount) becomes too blurry, you pivot towards predicting a **behavior**. 

**The Pivot:** We are abandoning the attempt to guess exact NIL contract dollar amounts. Instead, we are shifting the AI to answer a simple "Yes or No" question: **Based on this player's elite statistics and current media fame, will they enter the Transfer Portal at the end of the year?**

This is an incredibly powerful shift. We don't need to know an athlete's exact bank account balance to realize that they are playing amazingly but generating zero media hype. The AI will look at those mismatches and aggressively flag them as high-risk flight candidates for the upcoming off-season!
