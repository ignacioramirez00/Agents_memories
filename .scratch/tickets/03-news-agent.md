## What to build
Build a market intelligence agent that gathers real-time financial reporting free of charge via DuckDuckGo and Yahoo Finance, automatically differentiating between Argentine market instruments (CEDEARs, .BA tickers) and US equities.

## Acceptance criteria
- [ ] Implement search_news tool combining DuckDuckGo search and Yahoo Finance ticker news.
- [ ] Asset classification heuristic recognizes .BA suffixes and Argentine Merval instruments.
- [ ] news_agent node updates news_results in ResearchState and persists entries to the store namespace ("user", user_id, "news_history").
- [ ] Unit/integration tests in tests/test_news_agent.py validate news aggregation and state updates.

## Blocked by
- #2

