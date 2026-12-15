# Use the managed research path first

Check reachable tools in this chat and `space_profiles`, `app_list` and `app_get` before requesting anything. Select the Ren-managed server for each step when available. Inspect the actual tool schema before calling it. Some apps also offer OAuth; a missing personal account is not a reason to request one when the managed tool works. Never prompt for seven accounts. If an app is unavailable, use an equivalent reachable managed tool, narrow the scope or accept supplied evidence. Confirm coverage in scheduled chats too.

| Need | First call | Escalate only for a gap |
| --- | --- | --- |
| Locate pricing, docs, integrations or changelogs | Firecrawl `web_map` on the approved domain, filter paths, retain canonical URLs | Firecrawl `web_search` for missing or moved pages; Crawl4AI `web_map` as fallback. Mapping returns URLs, not page text. |
| Read known pages | Tavily `web_extract` for a short URL list, inspect each result | Crawl4AI `web_scrape` for full tables, Exa `web_contents_get` for targeted passages. Use a bounded Tavily `web_crawl` only when individual links are insufficient. |
| Discover alternatives | Exa `companies_search` using public buyer and workflow terms | Brave Search `web_search` for alternatives, local terms and independent sources. Confirm the official domain. |
| Check new developments | Crawl4AI `web_feed_read` for RSS/Atom and Brave Search `web_search_news` for nearby topics | PredictLeads `companies_news_events` or `companies_financing_events` for company-specific leads, Tavily `web_search_news` for missing coverage. Read the underlying source. |
| Interactive page | Browser (`ren-browser`), after static reading fails to expose a needed variant | Load `browser-use`, create an isolated public browser with `manage_browsers`, use `browser_repl` to inspect and switch controls, confirm the visible selection, then close the browser. No authenticated competitor sessions. |

Reuse the source inventory. Ordinary checks read only approved URLs and feeds; don't remap a site every day. Never run every provider on every item. Search snippets, indexed content, provider discovery times and crawl dates are leads, not proof of a launch or effective date. Verify important changes on primary pages. Do not assume the managed Firecrawl server provides scraping, hosted monitoring or webhook registration.

## Only for selected signals

- **Launches and reviews:** prefer Crawl4AI `producthunt_launches_today`, `producthunt_product_detail`, `trustpilot_business_reviews` or the relevant public review source. Use the connected Product Hunt app for selected products if needed. Read public release feeds directly. For connected GitHub repositories use only the native channel and its authorized `gh` reads. Check `channel_install_list` and `repository_list`; never request a GitHub registry app, register a webhook or reroute a repository for monitoring.
- **Hiring and expansion:** PredictLeads `companies_job_openings` or managed TheirStack `jobs_search`; record roles and locations in aggregate. Never collect applicant or employee profiles.
- **Social and advertising:** managed X `search_posts_recent`, YouTube `channel_videos_uploads`, Meta Ad Library `advertiser`. Use only approved public accounts and read operations. A new ad is evidence of messaging, not proof of spend or conversion.
- **SEO:** managed SpyFu `google_domain_ranked_keywords` or SerpApi `google_light`. Pin query, locale, device and observation method. Search position varies; avoid extrapolating traffic from a rank.
- **Internal inputs and outputs:** check selected files in Space Drive first. Only request access to external docs, reports, channels or trackers the owner chose. For missing apps use `app_registry_list`, verify the required operation and call `app_request_connect` in the owner's chat if needed. Wait for confirmation and retry a narrow read. For Slack verify the installed channel and mapping. Never initiate a connection request from a scheduled job.

Managed calls consume Ren credits. Before activation show estimated pages, searches, result rows and browser checks per cycle. Use available price metadata and estimates such as Crawl4AI `web_extract_estimate`; don't invent costs. If no estimate is available, agree on hard operation limits. Enforce limits across retries and fallbacks, prioritize the highest tier, record skipped coverage and stop at the cap.
