<picture>
  <source media="(max-width: 600px)" srcset="./assets/aurora-mobile.svg">
  <img src="./assets/aurora.svg" alt="Aashish Ravidas · Full-stack developer based in India" width="100%">
</picture>

<p align="center">
  <a href="mailto:ashishravidas25@gmail.com"><strong>Email</strong></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/aashish-ravidas-015447191">LinkedIn</a> &nbsp;·&nbsp;
  <a href="https://github.com/Aashish251/dev-portfolio/blob/main/public/Aashish_Ravidas_Resume.pdf">Résumé</a> &nbsp;·&nbsp;
  <a href="https://github.com/Aashish251?tab=repositories">Repos</a>
</p>

I build Java services and React apps. I like problems where **the order of events matters**, from deciding which trade fills first to working out when a store will run out of stock.

## Selected projects

### [Order Matching Engine](https://github.com/Aashish251/Order_Maching_Engine)

This Java engine matches buyers and sellers at the best available price. When prices tie, the earliest order wins. It publishes trades and order book updates separately.

[`MatchingEngine.java`](https://github.com/Aashish251/Order_Maching_Engine/blob/main/ome/src/main/java/com/project/ome/engine/core/MatchingEngine.java) · [Matching tests](https://github.com/Aashish251/Order_Maching_Engine/blob/main/ome/src/test/java/com/project/ome/engine/MatchingEngineTest.java)

<details>
<summary><strong>What happens when only part of an order fills?</strong></summary>

One of my [tests](https://github.com/Aashish251/Order_Maching_Engine/blob/main/ome/src/test/java/com/project/ome/engine/MatchingEngineTest.java) starts with an empty BTC–USD order book.

| Incoming order | Trade | Remaining bid |
| --- | --- | --- |
| Buy 2 BTC at $65,000 | None | 2 BTC |
| Sell 0.5 BTC at $65,000 | 0.5 BTC at $65,000 | 1.5 BTC |

The buyer keeps their place in the queue. The test checks that a single trade took place and that the book still holds the remaining 1.5 BTC.

</details>

### [ShopStream](https://github.com/Aashish251/shopstream)

An e-commerce backend built with Spring Boot, WebFlux and Kafka. If a product lookup fails, the order service still returns the order so the customer can see their history.

[Order service](https://github.com/Aashish251/shopstream/blob/main/order-service/src/main/java/com/hoangtien2k3/orderservice/service/impl/OrderServiceImpl.java) · [Kafka producer](https://github.com/Aashish251/shopstream/blob/main/payment-service/src/main/java/com/hoangtien2k3/paymentservice/event/EventProducer.java)

### [Inventory Risk Analyzer](https://github.com/Aashish251/inventory-risk-analyzer)

A TypeScript CLI that ranks products by how urgently they need a reorder. It compares days of stock left with supplier lead time and uses older sales data for slow-moving items.

[Risk calculation](https://github.com/Aashish251/inventory-risk-analyzer/blob/main/src/riskAnalyzer.ts) · [Sample data](https://github.com/Aashish251/inventory-risk-analyzer/tree/main/data)

### [SNM Medical](https://github.com/Aashish251/SNM_Medical)

A React and Node.js app for managing medical staff and duty rosters. The scheduling service checks whether a staff member is approved before adding them to a shift.

[Roster interface](https://github.com/Aashish251/SNM_Medical/blob/main/frontend/src/features/admin/admin/features/duty-chart/index.tsx) · [Scheduling service](https://github.com/Aashish251/SNM_Medical/blob/main/backend/src/services/dutyChartService.js)

## Tools I use

| Area | Technologies |
| --- | --- |
| Backend | Java, Spring Boot, WebFlux, Node.js, Express |
| Frontend | React, TypeScript, JavaScript, Tailwind CSS |
| Data and events | PostgreSQL, MySQL, MongoDB, Redis, Kafka, WebSockets |
| Cloud and operations | AWS, Docker, Kubernetes, GitHub Actions, Grafana, Zipkin |

<details>
<summary>More tools and what I’m learning</summary>

- I also work with Python, C++, HTML, CSS, Git, Linux, Postman, Firebase, Heroku and ZooKeeper.
- I'm exploring retrieval-augmented generation with LangChain, vector databases and LLM APIs.
- Ask me about system design, data structures, REST APIs or how to split a service into smaller pieces.

</details>

## GitHub activity

<picture>
  <source media="(max-width: 600px)" srcset="./assets/streak-mobile.svg">
  <img src="./assets/streak.svg" width="100%" alt="GitHub contributions, current streak and longest streak in the last year">
</picture>

<picture>
  <source media="(max-width: 600px)" srcset="./assets/activity-mobile.svg">
  <img src="./assets/activity.svg" width="100%" alt="Monthly GitHub contributions, active days, busiest day and public projects by primary language">
</picture>

### GitHub trophies

<picture>
  <source media="(max-width: 600px)" srcset="./assets/trophies-mobile.svg">
  <img src="./assets/trophies.svg" width="100%" alt="Personal milestone trophies for contributions, active days, public repositories and languages">
</picture>

### Contribution snake

<picture>
  <source media="(max-width: 600px)" srcset="./assets/snake-mobile.svg">
  <img src="./assets/snake.svg" width="100%" alt="A snake visits active dates on the same contribution calendar shown below my pinned repositories">
</picture>

<details>
<summary>How I count streaks and trophies</summary>

The streak card, monthly chart and snake use the same dates as my public GitHub contribution calendar, including partial months at both ends. A green square represents one active day. Its shade shows how many contributions I made. A streak counts consecutive active days and stays current through the end of the next day.

The trophies mark lifetime milestones. The first two count contributions and active days. The other two count public repositories I own and their distinct primary languages, excluding forks.

</details>

<!-- Maintainer notes
Keep README.md, assets/, scripts/ and .github/ together at the root of Aashish251/Aashish251.
GitHub Actions checks the graphics every six hours. For an immediate refresh, open Actions, choose
"Refresh profile charts" and select "Run workflow" on main. The workflow uses the
built-in token to commit only generated graphics. A failed run leaves the last graphics in place.
-->

## Elsewhere

[LeetCode](https://leetcode.com/u/ashishravidas25/) · [GeeksforGeeks](https://auth.geeksforgeeks.org/user/ashishravidas25/practice) · [Medium](https://medium.com/@ashishravidas25) · [X](https://x.com/im_aashish007) · [Instagram](https://www.instagram.com/im_aashish007/) · [Facebook](https://www.facebook.com/aashish.ravidas)

Want to talk about a project? [ashishravidas25@gmail.com](mailto:ashishravidas25@gmail.com)
