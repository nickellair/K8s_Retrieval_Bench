# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

K8s Retrieval Bench: Measuring which retrieval method actually works, and where. BM25, dense, hybrid and reranked retrieval scored on one hand-labelled eval set, so the differences are real and not noise.

## Commits

Never commit until the user explicitly approves it. Leave every change
unstaged in the working tree until then: no `git add`, no `git commit`, not
even for a fix that passes every check. Approval covers only the changes it
names, and does not carry over to later work.

One Conventional Commits line, no body, no `Co-Authored-By` trailer. Scope is the workspace: `feat(sparse)`, `fix(api)`, `docs(infra)`.
