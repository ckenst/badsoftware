# The Bad Software Company Insights - Knowing how things work still matters

Source: https://badsoftware.com/blog/knowing-how-things-work-still-matters.html

Summary: I’m trusting my AI coding agents with more work. I’m also paying attention to the details of what they produce.

Published: December 11, 2026

Tags: AI, Build

I’m trusting my AI coding agents with more work. I’m also paying attention to the details of what they produce.

As I continue to build for our clients, I’ve been able to accelerate that work by adjusting my harness to use multiple agents at a time. I’m using goals within Codex for longer, deeper work, and experimenting with different models and reasoning settings to improve my planning and roadmaps.

I’m also using more AI assistance for code reviews. I’m more comfortable letting agents write tests. I’m even running into my account limits more often. There’s a lot I want to try, and I keep finding more uses for these tools.

As I [wrote in my tooling update](https://www.kenst.com/my-ai-tooling-stack-the-december-2026-edition/), I hardly use my IDE anymore. More of my time goes into directing the work and evaluating what comes back.

And yet, when I look closely at code produced without much human intervention, I can see the mediocrity. The more I let AI generate test code, the more I notice choices that don’t seem as intentional as I’d like.

Just yesterday, I saw test code that tested a database directly rather than through APIs in an integration test. I get why the agent did that: it was trying to prove a certain condition worked and guard against errors. But the code seemed duplicative and unnecessary.

To some degree, moving up a level of abstraction means letting go of the details underneath. We want modular, well-tested, maintainable code. We should also focus on getting the outcomes we want. Reading every line ourselves doesn’t automatically get us there.

But delegating more work raises a question for me: how much do I need to understand to judge what comes back?

I don’t have a settled answer. My trust in these agents keeps growing, and I want to keep pushing what I can do with them. As we move to higher levels of abstraction, I think knowing things, really knowing how things work, will be a big differentiator in how well we judge the work we delegate.
