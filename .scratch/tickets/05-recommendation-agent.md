## What to build
Build an investment recommendation engine that lazily inquires for the user's risk tolerance when absent, synthesizes current portfolio positions with real-time news to output structured BUY/SELL/HOLD advice, and records recommendations immutably in long-term memory for auditing.

## Acceptance criteria
- [ ] recommendation_agent checks for user_profile in store namespace ("user", user_id, "profile").
- [ ] If profile is absent, returns an onboarding prompt requesting risk tolerance (conservative/moderate/aggressive).
- [ ] When profile is present, aggregates portfolio snapshot and news_results to produce structured RecommendationItem.
- [ ] Persists recommendation immutably to store under ("user", user_id, "recommendations").
- [ ] Unit tests in tests/test_recommendation.py verify lazy profile check and recommendation generation.

## Blocked by
- #3
- #4

