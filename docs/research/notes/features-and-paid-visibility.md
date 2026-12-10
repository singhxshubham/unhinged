# Special recommendation surfaces and paid visibility features (Hinge, Tinder, Bumble), state as of November 2026

Reading notes for the report writer:
- "Official" = company help center, newsroom or executive statement. These are marketing or self-reported claims unless stated otherwise.
- SwipeStats (swipestats.io) is a commercial site that sells profile analysis. Its blog posts are used here mainly as a secondary locator and for its own dataset figures. Where it repeats a claim without a traceable primary source, that is flagged.
- Several primary pages could not be fetched in this session (TechCrunch 2018 Most Compatible article, Mozilla Foundation report page, the de Vries paper on PMC, the Match Group Q3 2026 call transcript). These are listed under Gaps in the relevant section.

## 1. Daily single-pick features (Hinge Most Compatible, Coffee Meets Bagel daily bagels, Tinder and Bumble equivalents)

### Takeaway
Hinge Most Compatible is one mutual, algorithmically chosen suggestion per day that expires after 24 hours; the headline "8x more likely to result in dates" figure comes from Hinge's own 2018 trial and has never been independently replicated. Tinder's nearest equivalent is one free Top Pick per day; Bumble has no long-standing documented single daily pick, though its 2026 AI matchmaker "Bee" is moving that way.

### Cited Findings
- Hinge says (via a spokesperson, 2024) that it uses a variation of the Gale-Shapley algorithm combined with machine learning to pair people with partners they are most likely to prefer, based on liking history. — [Fortune, 18 Jan 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Most Compatible recommendations appear for both people at the same time and expire after 24 hours; in trials Hinge found the feature "8x more likely to result in dates". The figure is attributed to Hinge's own trials, relayed via TechCrunch's 2018 coverage. — [The Hustle, 1 Oct 2024](https://thehustle.co/hinge-machine-learning-algorithm)
- The Hustle also notes Hinge gives users little visibility into how the matching works, and that some users are frustrated by the opacity. — [The Hustle](https://thehustle.co/hinge-machine-learning-algorithm)
- A Hinge spokesperson said (2020) Most Compatible is decided based on "everything we have learned about them to date". Inputs described: likes and comments sent and received, and the private post-date "We Met" survey (did the date happen, would you see them again). One suggestion per day. — [Marie Claire UK, 29 Apr 2020](https://www.marieclaire.co.uk/life/sex-and-relationships/dating-app-hinge-most-compatible-696147)
- Hinge CEO Justin McLeod says Hinge builds an individual "taste profile" from who you like and who likes you back, weighted equally, and "we don't really have an attractiveness score". — [Fortune, 18 Jan 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Secondary description (Aug/Sep 2026): Most Compatible is still a live feature, one per day, "designed to be mutual" though the two users may see each other on different days, expires after 24 hours and cannot be recovered. The page repeats "8x more likely to go on a date" without a primary citation. — [SwipeStats](https://www.swipestats.io/blog/hinge-most-compatible)
- Coffee Meets Bagel: a curated "Suggested" batch arrives every day at noon, based on preferences and past likes and passes. Free users can like a limited number of Suggested profiles per day. A separate "Discover" tab shows extra nearby profiles that "may not meet your preferences". Premium adds unlimited Suggested and bonus bagels. In-app currency "beans" pays for flowers and boosts. — [Coffee Meets Bagel blog, 11 Oct 2023](https://www.coffeemeetsbagel.com/blog/so-it-s-your-first-day-on-cmb-here-s-what-you-need-to-know)
- Tinder: all users get one free Top Pick per day; the full daily set is for Gold and Platinum subscribers (see section 2). — [Tinder Help](https://www.help.tinder.com/hc/articles/360005039092)
- Bumble introduced an AI matchmaker called "Bee" earlier in 2026 that learns preferences, relationship goals and communication style to suggest matches; a "Dates" feature may explain why two people are a good fit before they connect. The full "reimagined" app was expected in Q4 2026 with rollout into early 2027. — [TechCrunch, 5 May 2026](https://techcrunch.com/2026/05/05/bumbles-paying-users-are-slipping-as-it-bets-on-an-overhaul-later-this-year/)

### Inferences
- Most Compatible is the clearest case where an app surfaces a pairing chosen for mutual predicted interest rather than one-sided appeal. That contrasts with Standouts, which McLeod says is weighted toward people you will like rather than people who will like you back (section 2).
- The 8x figure compares a hand-picked pair against an average recommendation, so it measures the quality of the selection, not a benefit a user can buy or trigger. It is also eight years old and predates Hinge's later model changes.
- Because one of the stated inputs is "We Met" feedback, the feature is one of the few places where real date outcomes feed back into ranking, by Hinge's own account.

### Gaps
- The brief describes the 8x claim as about phone-number exchange. The sources I could open word it as "8x more likely to result in dates". The original TechCrunch article (11 Jul 2018) could not be fetched, so I could not confirm whether Hinge's trial used phone-number exchange as its proxy for a date. Treat the proxy as unverified.
- No independent test of Most Compatible exists that I could find. The only number is Hinge's own.
- Hinge's current help center article on Most Compatible was not retrieved, so current official wording (and whether sending a like from it counts against the daily like cap) is unconfirmed. SwipeStats implies HingeX users may get more than one, which I could not verify.
- Coffee Meets Bagel's current number of daily bagels and expiry rules are not stated in the 2023 official post; no 2026 official source was retrieved.
- Details of Bumble's relaunched app as shipped in Q4 2026 (whether it has a formal single daily pick) were not found.

## 2. Curated "top profiles" feeds (Hinge Standouts, Tinder Top Picks, Bumble) and the "rose jail" criticism

### Takeaway
Hinge officially describes Standouts as the profiles "getting the most attention" that also fit your preferences, and you can only respond to them with a Rose; Hinge's own help page says Standouts only "may" later appear in Discover, which is the closest thing to confirmation of the "rose jail" complaint. There is no independent audit showing that Standouts profiles are systematically withheld from the free Discover feed, and Hinge's CEO denies steering users toward payment.

### Cited Findings
- Official definition: Standouts is "a list of profiles receiving a lot of attention, who still meet your preferences", available to all Hinge users. — [Hinge Help: Standouts vs Enhanced Recommendations](https://help.hinge.co/hc/en-us/articles/13721759938835-What-is-the-difference-between-Standouts-and-Enhanced-Recommendations)
- Official mechanics: a feed of profiles getting the most attention, tailored to your preferences and recent activity; a new batch daily; in Standouts you can only send Roses, not Likes; "A Rose ensures your profile moves to the top of their Likes You"; a "Next Refresh" timer shows how long you have before the set is replaced. — [Hinge Help: Standouts](https://help.hinge.co/hc/en-us/articles/360057625534)
- On overlap with the normal feed, the same official page says some Standouts may later appear in Discover but this is not guaranteed, because these profiles get a lot of attention and may no longer be looking. — [Hinge Help: Standouts](https://help.hinge.co/hc/en-us/articles/360057625534)
- Launch (Dec 2020): Standouts was introduced as a daily-refreshing feed showing the best Prompts and Photo Prompts from people the algorithm considers well matched, curated from past activity. Liking someone from Standouts required a Rose. One free Rose every Sunday, usable in Discover too. Extra Roses cost $3.99 each or six for $19.99 at launch. Hinge's then CPO Tim MacGougan told The Verge the higher price should keep Roses "sacred". — [Global Dating Insights, 9 Dec 2020](https://www.globaldatinginsights.com/news/hinge-reveals-standouts-and-roses/)
- "Rose jail": Fortune uses the term for users' complaint that Hinge hides the most attractive profiles in Standouts, reachable only by Rose. McLeod's reply: Standouts are "people that are a bit more weighted towards, you're likely to like them versus they're likely to like you back". He denied the algorithm steers users toward paying, saying "overall user growth is the lifeblood of our company" and "We have a principle that the free product is sacred". On scarcity: "If everyone had unlimited Roses, then that Rose wouldn't mean anything anymore". — [Fortune, 18 Jan 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Tinder Top Picks: a premium feature for Gold and Platinum "designed to highlight your most swipe-worthy potential matches". All users get one free Top Pick a day; Gold/Platinum see the full daily set; interacting with the set requires Gold or Platinum; refreshes every 24 hours; extra Picks can be bought and last 24 hours; may be unavailable in some markets. — [Tinder Help: Top Picks](https://www.help.tinder.com/hc/articles/360005039092)
- Tinder sells Top Picks a la carte alongside Super Likes, Boosts and Super Boosts. — [Tinder Help: consumables](https://www.help.tinder.com/hc/en-us/articles/115003636746)
- Bumble: the official paid-features page lists no curated "top profiles" feed. The paid see-who-liked-you surface is the "Liked You" queue (Beeline), from the Premium tier up. — [Bumble Support](https://support.bumble.com/hc/en-us/articles/32668790872733)

### Inferences
- McLeod's own description confirms the core of the criticism in softer terms: Standouts is deliberately skewed to profiles the viewer will want, with less weight on whether interest is likely to be returned. So a Rose sent from Standouts is, on average, aimed at a harder target than a like in Discover.
- Hinge's wording ("may appear in Discover, not guaranteed") is consistent with either reading: (a) Standouts are held out of Discover, or (b) they are popular profiles that would rarely reach you in Discover anyway. Hinge has not published which is true.
- Tinder Top Picks uses the same commercial structure (a curated high-appeal set, one free taste, the rest paid), but it gates by subscription rather than by a per-contact token.

### Gaps
- No independent evidence (academic, journalistic experiment or regulator finding) was found that proves or disproves that Standouts profiles are removed from the normal Discover feed. The claim circulates on Reddit and coach blogs. Fortune did not test it.
- No published data on how often Standouts Roses convert to matches compared with Discover likes.
- Typical number of Standouts per day (around 10 is commonly stated) has no official source that I retrieved.
- Tinder has not published how Top Picks are selected beyond the marketing description.

## 3. Premium likes (Hinge Roses, Tinder Super Like, Bumble SuperSwipe and Compliments/Notes)

### Takeaway
Roses and HingeX Priority Likes are officially documented as going to the top of the recipient's Likes You list, and Tinder says a Super Like "prioritises" your profile for the recipient; Bumble only says a SuperSwipe signals stronger interest. The effect claims (Roses 2x for dates, Super Like 3x for matches and 70% longer chats) are company figures with no disclosed method, and the one outside dataset available shows no advantage for heavy Super Like users.

### Cited Findings
Hinge Roses
- Official: "If you send a Rose to another user, it will appear at the Top of their Likes You Screen when they open the app." Free users get 1 free Rose a week; free Roses do not accumulate. Roses are sold in packs of 3, 12 or 50. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- Company claim: McLeod said "Roses are two times more effective at actually getting you on a date" (Jan 2024). A pack of three cost about $10 at the time. — [Fortune, 18 Jan 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Launch pricing (Dec 2020): $3.99 each or six for $19.99. — [Global Dating Insights](https://www.globaldatinginsights.com/news/hinge-reveals-standouts-and-roses/)
- Secondary: SwipeStats repeats "2x more effective than likes, 3x with a comment" as a Hinge claim but gives no primary source, and has no dataset of its own on Roses. — [SwipeStats](https://www.swipestats.io/blog/hinge-standouts)

Tinder Super Like
- Official mechanics: a Super Like shows stronger interest and "your profile will be prioritized for the person you've sent one to". Gold and Platinum get free weekly Super Likes (unused ones expire); more can be bought in packs. The current help page contains no numerical effect claim. — [Tinder Help: Super Like](https://www.help.tinder.com/hc/en-us/articles/115004493543)
- Origin of the numbers: at global rollout (1 Oct 2015) Tinder said users in the Australian beta (started early Sept 2015) had "3x the likelihood of finding a match" through a Super Like, and that conversations begun with a Super Like lasted about 70% longer. No sample size or method was given, and Tinder does not disclose its baseline conversation length. At that time free users got 1 Super Like per day and Plus users 5 per day. — [TechCrunch, 1 Oct 2015](https://techcrunch.com/2015/10/01/tinders-super-like-rolls-out-globally/?ncid=rss)
- Platinum adds "Message Before Matching", which attaches a note (140 characters) to a Super Like. — [SwipeStats, Mar 2026](https://www.swipestats.io/blog/tinder-subscription)
- Outside data: in SwipeStats' donated-data set (7,000+ Tinder profiles, 294 million swipes), the top 1% of Super Like senders (3,248 or more sent) had a 1.94% match rate against a 2.04% median for all users. SwipeStats notes this is correlation, not causation. Extra Super Likes cost roughly $1.50 to $3.33 each depending on pack, varying by age and location. — [SwipeStats](https://www.swipestats.io/blog/super-like-on-tinder)

Bumble SuperSwipe and Compliments/Notes
- Official: a SuperSwipe signals strong interest before a match and the recipient sees it went beyond a normal swipe. "Notes (formerly Compliments)" let you send a message before matching, tied to a photo or prompt. Weekly allowances: Boost tier 5 SuperSwipes; Premium+ 10 SuperSwipes and 2 Notes. Allowances expire and renew weekly. — [Bumble Support](https://support.bumble.com/hc/en-us/articles/32668790872733)
- Bumble's older help page still uses the name Compliments: "Send a Compliment to let them know what made them stand out before a match"; Premium+ gets ten SuperSwipes and two Compliments a week. — [Bumble Help: Premium+](https://bumble.com/en/help/what-is-bumble-premium-plus)
- Bumble Premium+ also lists "faster delivery of your likes" as a benefit. — [Bumble Support](https://support.bumble.com/hc/en-us/articles/32668790872733)

### Inferences
- Queue placement, by documentation strength: Hinge Rose (explicit, top of Likes You), HingeX Priority Like (explicit, top of Likes You for 7 days, see section 4), Tinder Super Like (explicit that the profile is prioritised for that recipient, but no stated position), Bumble SuperSwipe (no placement claim at all; it is a visible signal only).
- The practical value of top-of-queue placement depends on how long the recipient's queue is. For someone with hundreds of pending likes it is the difference between being seen and not; for someone with few it changes little. This follows from the mechanics rather than any published test.
- Company effect figures are not controlled comparisons a user can rely on: people choose whom to Rose or Super Like, so selection effects are built in, and Tinder's 3x figure is from a 2015 beta in one market.
- The SwipeStats finding suggests that using Super Likes heavily does not lift overall match rate. It does not tell us whether a single Super Like raises the odds with that one person.

### Gaps
- No academic study or controlled field experiment on Roses, Super Likes or SuperSwipes was found. Hinge has not published the method behind "2x".
- I could not find a primary Hinge source for "3x with a comment".
- Bumble publishes no effect size for SuperSwipe or Notes, and no statement on where they sit in the recipient's stack.
- Current Bumble SuperSwipe, Note and Hinge Rose prices were not retrieved from an official page. App store prices vary by user and country.

## 4. Visibility boosts and priority placement (Tinder Boost/Super Boost/Priority Likes, Hinge Boost/Superboost/Skip the Line/Priority Likes, Bumble Spotlight)

### Takeaway
All three apps sell the same two things: a time-limited push to the front of nearby people's stacks (Boost, Spotlight) and a standing queue advantage for top-tier subscribers (HingeX Skip the Line and Priority Likes, Tinder Platinum Priority Likes, Bumble Premium+ priority placement). Tinder's own help text says free users' likes are shown after Platinum users' likes, which is the most direct official admission that paying reorders the queue. Claimed multipliers refer to profile views, not matches, and none has independent verification.

### Cited Findings
Tinder
- Boost and Super Boost temporarily make you one of the top profiles in your area. Claimed "up to 10x more profile views" for Boost and "up to 100x" for Super Boost. Tinder says they "don't guarantee a match" but improve your chances, including after the Boost ends. Matches made during a Boost are marked with a purple lightning bolt. — [Tinder Help: Boost](https://www.help.tinder.com/hc/en-us/articles/115003638126-Used-Boost-but-didn-t-get-any-new-matches)
- Priority Likes (Platinum only, not sold separately): your Likes and Super Likes are seen sooner, "before the Likes of non-subscribers". Tinder adds there is no guarantee people will see your likes because other factors, such as their Discovery preferences, also apply. — [Tinder Help: Priority Likes](https://www.help.tinder.com/hc/en-us/articles/360046802931)
- Gold includes 1 Boost per month (30 minutes) and 5 Super Likes per week; five individual Boosts cost about $35 (Mar 2026, US). — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)
- Tinder Select ($499/month, invite-only) allows direct messages to up to 2 people a week without matching, a SELECT badge, and an unblurred profile in others' Likes You grid. — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)

Hinge
- Boost: "puts your profile front and center, making you more visible to potential matches for one hour". Superboost does the same for 24 hours. "Other users won't know you're being Boosted." A summary at the end shows how many extra people viewed you; a lightning bolt marks likes received because of the Boost. The official page states no multiplier. — [Hinge Help: What is Boost](https://help.hinge.co/hc/en-us/articles/360049500113-What-is-Boost)
- HingeX "Skip the Line": "boosts your profile towards the top of daters' feeds", needs no activation and lasts for the whole subscription. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- HingeX "Priority Likes": "Similar to Roses, any Like a subscriber sends will stay at the top of the user's Likes You Page for 7 days", after which it becomes a normal like. Priority Likes "look the same as regular Likes" to the recipient. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- Approximate US prices (2026): Boost about $9.99 for one hour, 3 for about $26.97, 5 for about $39.95; Superboost about $29.99 for 24 hours. The same page attributes an "up to 11x more profile views" claim to Hinge without a traceable primary quote. — [SwipeStats](https://www.swipestats.io/blog/hinge-boost)
- Anecdotal tests only: one YouTuber's 3 Boosts (about CAD 40) gave 8 likes and 3 matches. There is no controlled Hinge Boost study. — [SwipeStats](https://www.swipestats.io/blog/hinge-boost)

Bumble
- Spotlight "advances your profile to the top of the stack to be viewable by more people instantly for 30 minutes". — [Bumble Help: Premium+](https://bumble.com/en/help/what-is-bumble-premium-plus)
- Bumble says Spotlight puts you "within others' first few swipes", works "without anyone knowing you paid to promote your profile", and recommends activating between 6 and 10 pm. No multiplier is claimed and matches are not promised. Boost and Premium tiers get one 30-minute Spotlight a week; Premium+ gets two; non-subscribers can buy one or a pack of five (150 minutes). — [Bumble The Buzz: Spotlight](https://bumble.com/the-buzz/bumble-spotlight)
- Premium+ adds "priority placement in people's feeds" and "faster delivery of your likes" on a standing basis. — [Bumble Support](https://support.bumble.com/hc/en-us/articles/32668790872733)

### Inferences
- What these features change in ranking, as far as the companies disclose: (1) Boost/Spotlight raises your position in the candidate stack of nearby users whose filters you already fit, for a fixed window; it does not widen who is eligible to see you. (2) Priority Likes change the order of the recipient's incoming-likes queue, and on Tinder also when your card appears in the stack of people you liked. (3) Skip the Line and Bumble Premium+ placement are a permanent, unspecified upward weighting in other people's feeds.
- Visibility is zero-sum inside a city: there is a fixed number of top slots in each person's stack. If paying users are moved up, non-payers are necessarily moved down relative to them. Tinder's Priority Likes text states this directly for likes.
- "Up to 10x/100x views" is a ceiling figure about impressions. Views convert to matches only at the profile's normal like-back rate, so a weak profile gets more rejections, not proportionally more matches. Tinder's own help article exists because users report Boosts with no new matches.
- Hinge's Superboost at about 3x the price for 24x the duration suggests the visibility lift per hour is much lower than a one-hour Boost. That is an inference from pricing and is not confirmed by Hinge.

### Gaps
- No official source retrieved for Hinge's "11x" Boost figure; treat as unverified marketing.
- Tinder's help page does not state Boost duration; the 30-minute figure comes from a secondary source.
- No company discloses the size of the Skip the Line, Priority Likes or Premium+ weighting.
- An ethics paper exists on this exact topic (Bouke de Vries, "Selling visibility-boosts on dating apps: a problematic practice?", Ethics and Information Technology, 2023, [PMC listing](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10191813/)). The full text could not be fetched (blocked by a browser check), so its arguments are not summarised here. From the title and venue it is a normative analysis, not an empirical measurement.
- No independent measurement of actual impression multipliers during a Boost or Spotlight was found.

## 5. Subscription tiers, who-you-see vs who-sees-you, and pricing (including India)

### Takeaway
In each app the lower tier mostly removes limits and adds filters (changing who you see and how many people you can like), while only the top tier (HingeX, Tinder Platinum, Bumble Premium+) buys standing priority in other people's feeds or queues. Prices are personalised and vary by age, region and platform, so any figure is a range; verified current India prices were not found.

### Cited Findings
Hinge
- Hinge+ and HingeX both give unlimited likes, the ability to see all incoming likes at once, extra Discover filters (height, children, family plans, education, politics, drinking, smoking, marijuana, drugs, Signals badge) and sorting of incoming likes by Last Active and Nearby. Free users can see one incoming like at a time and sort by Your Type and Recent. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- HingeX only: "See Compatible People Sooner" (uses shared preferences and recent activity to move profiles you are expected to like toward the top of your Discover feed), Skip the Line, and Priority Likes. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- Hinge's help center describes "See compatible people sooner (HingeX Exclusive)" as ranking likely matches higher in Discover; this is the feature previously marketed as Enhanced Recommendations. — [Hinge Help: Standouts vs Enhanced Recommendations](https://help.hinge.co/hc/en-us/articles/13721759938835-What-is-the-difference-between-Standouts-and-Enhanced-Recommendations)
- Approximate US prices (page dated Jul/Sep 2026): Hinge+ about $8.99/week, $29.99/month, $59.99 for 3 months, $89.99 for 6 months. HingeX about $14.99/week, $49.99/month, $99.99 for 3 months, $149.99 for 6 months. The page says Hinge prices vary with age and location. — [SwipeStats](https://www.swipestats.io/blog/hinge-subscription)
- Earlier reference point (Jan 2024): Hinge+ about $15 a week or about $200 a year; HingeX nearly $300 a year. Free users could set preferences only for location, age range, ethnicity, religion and maximum distance. — [Fortune](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Q3 2026: Hinge is testing a lower-priced subscription aimed at women and price-sensitive users with extra filters and custom location boundaries; the CFO said early tests improved paid conversion for men and women, more for women, with expansion expected in Q4 2026. Hinge revenue was $220.6M (up 19%), paying users up 23%. Hinge "recently relaunched in India". — [Global Dating Insights, 3 Nov 2026](https://www.globaldatinginsights.com/featured/match-group-q3-2026-results-hinge-growth-and-new-plans-for-tinder/)

Tinder
- Tier features (Mar 2026): Plus = unlimited likes, unlimited rewinds, Passport, no ads, incognito. Gold = Plus + See Who Likes You, 5 Super Likes a week, 1 Boost a month, daily Top Picks. Platinum = Gold + Message Before Matching, Priority Likes, and a view of likes sent in the last 7 days. Select = invite-only at $499/month. — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)
- US list prices (Mar 2026): Plus $12.99/week, $24.99/month; Gold $18.99/week, $39.99/month; Platinum $24.99/week, $49.99/month; 6-month plans work out to $16.66, $23.33 and $29.99 per month. Prices are dynamic; users 28 and older generally pay more. — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)
- Q3 2026: Tinder direct revenue $480M (down 2%); daily active users returned to year-on-year growth in September 2026 for the first time in about three and a half years. A new real-time recommendation system is expected by end of 2026, and Tinder plans to focus more on monetisation in 2027. Match Group overall: revenue $891M (down 3%), payers 13.8M (down 5%), revenue per payer $21.19 (up 3%). — [Global Dating Insights, 3 Nov 2026](https://www.globaldatinginsights.com/featured/match-group-q3-2026-results-hinge-growth-and-new-plans-for-tinder/)
- 98% of Match Group revenue comes from subscriptions and in-app purchases by paying users, per its SEC filing. — [CBS News, 15 Feb 2024](https://www.cbsnews.com/news/tinder-and-hinge-dating-apps-match-group-lawsuit/)

Bumble
- Boost = unlimited likes, 5 SuperSwipes and 1 Spotlight a week, Extend (72 extra hours), Rematch, unlimited Backtrack. Premium = Boost + "Liked You" queue, advanced filters, Incognito, Travel Mode. Premium+ = Premium + photo insights, faster delivery of likes, priority placement in feeds, 2 Notes, 10 SuperSwipes and 2 Spotlights a week. — [Bumble Support](https://support.bumble.com/hc/en-us/articles/32668790872733)
- Bumble Q2 2026 (reported 10 Aug 2026): about 3.2M paying users in total (down 16.4%), about 2.08M on the Bumble app; revenue $210.5M (down 15.2%); average revenue per paying user $21.96. The company says it is redesigning its matching algorithms as part of a platform migration. — [Pulse 2.0](https://pulse2.com/bumble-reimagined-app-overhauls-matching-algorithms-and-adds-group-experiences-as-paying-users-fall-16/)

India
- India was one of six countries in the Consumers International and Mozilla study of Tinder Plus pricing (Feb 2022), which found personalised pricing there too (details in section 8). — [Consumers International](https://consumersinternational.org/news-resources/news/releases/new-research-consumers-worldwide-concerned-by-opaque-online-pricing)
- 2018 India data point: HuffPost India found the same Tinder premium service priced at Rs 520 for a 25-year-old, Rs 1,099 for a 33-year-old woman and Rs 1,600 for a 36-year-old man, with slightly lower prices on Android than on Apple. — [Global Dating Insights, 11 Jun 2018](https://www.globaldatinginsights.com/news/tinder-continues-to-vary-prices-by-age-in-india/)

### Inferences
- Features that change who you see: filters, "See Compatible People Sooner"/Enhanced Recommendations (HingeX), Top Picks (Tinder Gold+), Passport/Travel Mode, and seeing the full Likes You queue.
- Features that change who sees you: Boost/Super Boost/Spotlight (temporary), Skip the Line and Priority Likes (HingeX), Priority Likes (Tinder Platinum), Premium+ priority placement and faster like delivery (Bumble), plus Roses/Super Likes/SuperSwipes per contact.
- Unlimited likes is the main product of the entry tiers. It raises volume but does not move you up anyone's stack.
- Companies' reported metrics show the commercial logic: revenue per payer is rising while payer counts fall at Match Group and Bumble, so more revenue is being extracted from fewer, heavier spenders.

### Gaps
- No verified November 2026 India prices (INR) for Hinge+, HingeX, Tinder tiers or Bumble tiers were found. App store listings show ranges and what a given user sees depends on age and account. The 2018 Tinder India figures are old and should not be presented as current.
- Bumble tier prices were not on any official page retrieved.
- Brand-level a la carte revenue share for Tinder and Hinge in 2026 was not retrieved (the Q3 2026 transcript could not be fetched).
- One aggregator (subger.com) showed internally inconsistent Hinge prices and was not used.

## 6. Like limits for free users and how they shape the system

### Takeaway
Free caps are roughly 8 likes a day on Hinge, about 100 right swipes a day on Tinder and about 25 on Bumble, but none of these numbers appeared on the official pages retrieved; they come from secondary sources. The caps are the main trigger for subscribing, and on Hinge the cap has tightened over time (10 a day in 2020).

### Cited Findings
- Hinge officially says only that free users can send "a select number of likes per day"; subscribers get unlimited likes. — [Hinge Help: Subscription and Purchase Benefits](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- Secondary: free Hinge users get 8 likes per day, resetting at 4:00 am local time, unused likes do not roll over. "Your Turn Limits" (global launch 2024) stop anyone, including payers, from sending new likes while they have 8 or more unanswered chats. About 1.9 million of roughly 38 million registered Hinge users pay (about 5%). — [SwipeStats](https://www.swipestats.io/blog/how-many-likes-a-day-on-hinge)
- In April 2020 the Hinge free cap was reported as 10 likes per day. — [Marie Claire UK](https://www.marieclaire.co.uk/life/sex-and-relationships/dating-app-hinge-most-compatible-696147)
- Tinder free tier: about 100 right swipes per day, with ads (secondary, Mar 2026). — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)
- Tinder Super Like allowance: free users 1 per day at launch in 2015. — [TechCrunch, 2015](https://techcrunch.com/2015/10/01/tinders-super-like-rolls-out-globally/?ncid=rss)
- Bumble free tier: about 25 right swipes per day on a rolling 24-hour reset; a 24-hour unlimited-likes pass is offered for about $6.99 when likes run out (secondary). — [SwipeStats](https://www.swipestats.io/blog/bumble-likes-per-day)
- Usage skew in donated Tinder data (7,000+ profiles, 294M swipes): average male match rate about 2%, average male right-swipe rate 53%, women's average match rate above 50%, top 10% of men capture 67% of matches. — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription); [SwipeStats](https://www.swipestats.io/blog/how-many-likes-a-day-on-hinge)

### Inferences
- A tight cap (Hinge) forces selectivity and makes each like, and especially the one weekly Rose, scarce. That scarcity is what gives paid Roses and unlimited likes their value. McLeod's "sacred" remark about Roses states the scarcity logic openly.
- With male match rates around 2% on Tinder, a free cap mainly constrains men, who are also the main buyers of unlimited likes and boosts. That is an inference from the usage skew, not a company statement.
- Hinge's "Your Turn Limits" is a cap that applies to payers too, which is a rare example of a limit meant to protect the recipient side.

### Gaps
- No official current statement of the exact free cap from Hinge, Tinder or Bumble was retrieved. Tinder is widely reported to vary its cap by user.
- SwipeStats data is self-selected (users who chose to upload their exports) and mostly Tinder; it is not a representative sample.

## 7. Does paying change your underlying ranking after the boost ends, and are free users deprioritised?

### Takeaway
There is no independent evidence either way on lasting ranking effects. What is documented is relative deprioritisation by design: Tinder says Platinum likes are seen "before the Likes of non-subscribers", HingeX keeps subscribers near the top of feeds for as long as they pay, and Bumble Premium+ gives priority placement. No source shows that apps actively punish free users or that a past purchase permanently raises a profile's score.

### Cited Findings
- Tinder Priority Likes: Platinum subscribers' likes are seen "before the Likes of non-subscribers". — [Tinder Help](https://www.help.tinder.com/hc/en-us/articles/360046802931)
- Tinder says Boost and Super Boost are effective at improving your chances "even after the Boost ends" (no mechanism or data given). — [Tinder Help](https://www.help.tinder.com/hc/en-us/articles/115003638126-Used-Boost-but-didn-t-get-any-new-matches)
- HingeX Skip the Line lasts as long as the subscription; a Priority Like reverts to a regular like after 7 days. — [Hinge Help](https://help.hinge.co/hc/en-us/articles/38014282744595-Subscription-and-Purchase-Benefits)
- Hinge's CEO denies the algorithm steers users toward paid accounts and says growth depends on getting people on dates: "When we help people get on more dates, we grow faster". — [Fortune, 18 Jan 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- A proposed class action filed 14 Feb 2024 in federal court in California by six plaintiffs alleges Tinder and Hinge lock users into a "perpetual pay-to-play loop", use hidden algorithms and dark patterns, and push repeated upgrades and add-on purchases. Match Group called the suit "ridiculous" with "zero merit" and said its model does not rely on advertising or engagement metrics. These are allegations, not findings. — [CBS News, 15 Feb 2024](https://www.cbsnews.com/news/tinder-and-hinge-dating-apps-match-group-lawsuit/)
- One self-run user test reported by SwipeStats (500 likes per tier, one person): HingeX 12 matches (2.4%), free 10 (2.0%), Hinge+ 8 (1.6%). — [SwipeStats](https://www.swipestats.io/blog/hinge-subscription)
- One YouTuber's Tinder comparison: 3 matches a month on free, 4.6 on Gold, 14.6 on Platinum. Single person, uncontrolled. SwipeStats notes its own export dataset "does not identify subscription tiers", so it cannot measure a paid-versus-free effect. — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)

### Inferences
- "Paying keeps you on top" is true only while you are paying or boosting, as far as official descriptions go. Every documented paid advantage is tied to an active subscription or a timed consumable.
- A plausible indirect carry-over exists: extra exposure during a boost produces more likes received, and Hinge says its taste-profile model learns from who likes whom. So a boost could feed the model more positive signals. Equally, more exposure to people who pass could feed it negative signals. No company has said which effect dominates, and no outside study has measured it.
- Free users are "deprioritised" in the relative sense that paid users are placed ahead of them in limited slots. Evidence of deliberate throttling of free users beyond that (shadow-limiting to induce purchase) is anecdotal only.
- The two single-user tests are too small to conclude anything; the Hinge one shows differences well within noise.

### Gaps
- No academic field experiment, audit study or regulator finding was found that measures post-boost ranking or throttling of non-payers on Hinge, Tinder or Bumble.
- The current status of the 2024 Match Group "addictive design" class action (reported elsewhere as sent to arbitration) was not verified in this session.
- Tinder's Elo-score history and its 2019 statement that Elo was retired are relevant background but were not re-sourced here; another researcher covering core ranking should carry that.

## 8. Independent evidence: studies, journalism, consumer investigations, data analyses

### Takeaway
The strongest independent evidence concerns pricing, not effectiveness: Consumers International and Mozilla (2022) showed Tinder Plus prices varied up to five-fold for the same service, with age a clear factor. For the effect of paid features on views, likes, matches or dates, there is essentially no independent, controlled evidence; what exists is company claims, donated-data correlations and single-person tests.

### Cited Findings
Personalised pricing
- Consumers International and Mozilla Foundation (released 8 Feb 2022) studied Tinder Plus pricing in six countries: the US, South Korea, New Zealand, India, the Netherlands and Brazil. Some users were "unknowingly charged up to five times more" for the same service; up to 31 distinct price points were found in a single country; in five of six countries older users were charged more, and people aged 30 to 49 paid on average 65.3% more than those aged 18 to 29. Pricing was attributed to age and "other unknown factors". References to tailored offers were buried in Tinder's terms. In the accompanying survey 97% expressed some concern about personalised pricing. — [Consumers International](https://consumersinternational.org/news-resources/news/releases/new-research-consumers-worldwide-concerned-by-opaque-online-pricing)
- Tinder's response at the time: it does not use gender identity, sexual orientation, race, religion or other demographic data in pricing; it had offered lower prices to users aged 18 to 28 and was ending that in the US, UK, Brazil and Australia and then worldwide; it runs randomised price tests and prices vary by platform. — [Consumers International](https://consumersinternational.org/news-resources/news/releases/new-research-consumers-worldwide-concerned-by-opaque-online-pricing)
- The price differences persisted after Tinder faced a $24 million lawsuit over age-based pricing in California. — [Consumers International](https://consumersinternational.org/news-resources/news/releases/new-research-consumers-worldwide-concerned-by-opaque-online-pricing)
- A $60.5M California age-based pricing class settlement covering about 268,000 residents got preliminary approval in January 2026 with a final hearing set for May 2026 (as reported by SwipeStats citing ClassAction.org). — [SwipeStats](https://www.swipestats.io/blog/tinder-subscription)
- Partner consumer bodies (CHOICE in Australia, Consumer NZ) published the same findings as a worldwide price discrimination issue. — [CHOICE](https://img.choice.com.au/about-us/media-releases/2022/february/new-research-finds-tinder-plus-price-discrimination-is-a-worldwide-issue); [Consumer NZ](https://consumer.org.nz/consumer-rights-and-campaigns/data-and-privacy/over-thirty-you-could-be-paying-more-to-swipe-right)
- India, 2018: HuffPost India documented age-linked Tinder prices from Rs 520 to Rs 1,600 for the same service. — [Global Dating Insights](https://www.globaldatinginsights.com/news/tinder-continues-to-vary-prices-by-age-in-india/)

Effectiveness
- Tinder Super Like "3x" and "70% longer" figures: company-reported, from a 2015 Australian beta, with no method disclosed. — [TechCrunch, 2015](https://techcrunch.com/2015/10/01/tinders-super-like-rolls-out-globally/?ncid=rss)
- Hinge Rose "2x" for dates: CEO statement, no method disclosed. — [Fortune, 2024](https://fortune.com/2024/01/18/hinge-ceo-justin-mcleod-interview-attractiveness-score-algorithm-rose-jail/)
- Hinge Most Compatible "8x": Hinge trial, 2018. — [The Hustle](https://thehustle.co/hinge-machine-learning-algorithm)
- Donated-data analysis: heaviest Super Like users on Tinder had a slightly lower match rate (1.94%) than the median user (2.04%); correlation only. — [SwipeStats](https://www.swipestats.io/blog/super-like-on-tinder)
- MEL Magazine informal poll: about half of respondents said Super Likes do not increase their chances of matching (sample size not stated). — [SwipeStats](https://www.swipestats.io/blog/super-like-on-tinder)
- Academic literature located: an ethics paper on selling visibility boosts (de Vries, Ethics and Information Technology, 2023) and a psychology paper on willingness to pay for dating apps. Neither measures feature effectiveness. — [PMC listing](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10191813/); [PMC: Willingness to Pay for a Dating App](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9916160/)

### Inferences
- The evidence base is lopsided. Independent bodies have shown that what you pay is personalised and opaque. Nobody outside the companies has shown what you get for it.
- Companies hold the data needed to answer the question (randomised exposure tests are routine internally) and publish only favourable headline multipliers, mostly about views or about self-selected premium likes. The absence of published match or date outcomes for Boost-type products is itself informative.
- A fair summary for a reader: premium likes reliably buy queue position on Hinge and Tinder; boosts reliably buy a short burst of impressions; top tiers buy standing priority over non-payers; whether any of this yields more dates depends on the profile's baseline appeal and is unproven by independent research.

### Gaps
- The Mozilla Foundation report page itself could not be fetched; country-level price ranges (including India figures in INR) from the 2022 study were not retrieved. The Consumers International release gives only the aggregate findings above.
- I found no Which? or Consumer Reports investigation specific to dating app paid features in this session; the 2022 work was by Consumers International, Mozilla and national partners such as CHOICE and Consumer NZ.
- No peer-reviewed field experiment on Boost, Super Like, Rose or subscription effects was found. An IZA discussion paper using a Tinder field experiment exists ([IZA DP 11933](https://docs.iza.org/dp11933.pdf)) but, from its listing, it studies partner preferences rather than paid features and was not read.
- No 2026 investigative journalism testing paid features (for example paired accounts with and without subscriptions) was located.
