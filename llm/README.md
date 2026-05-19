<!--
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
-->

# LLM Usage

This project used large language model assistance during development. The LLM was used as a support tool, not as an autonomous author of the final system.

## Model

- OpenAI ChatGPT / Codex through the coding assistant interface.

## How It Was Used

LLM assistance was used for:

- explaining assignment requirements and converting them into implementation checklists;
- drafting and refining README and private planning notes;
- helping debug local development issues, including virtual environments, Jupyter Notebook setup, FastAPI errors, Elasticsearch connection errors, and Kubernetes port-forwarding;
- suggesting API/frontend integration checks;
- helping write or revise small code changes after the team had decided the intended behaviour;
- reviewing notebook analysis wording and report paragraphs for clarity.

## Validation

All LLM-assisted outputs were reviewed by team members before being used. Code changes were checked against the repository structure, run locally where practical, and adjusted to match the actual data sources, Elasticsearch index, FastAPI endpoints, and Jupyter Notebook outputs. Analytical statements in the report were based on the notebook results rather than unsupported LLM-generated claims.

## Limitations

LLM output can be incomplete or incorrect, especially when it does not have direct access to the current cloud environment or live Elasticsearch contents. For this reason, deployment commands, API responses, notebook outputs, and report conclusions were verified by the team before final submission.
