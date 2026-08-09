# Portfolio Content — sohaggain.com

## Project Title
Production AI Automation Platform

## One-line description
A secure, observable, human-in-the-loop AI agent platform unifying CRM, project management, communication, and payments automation.

## Problem
Businesses running lead handling, CRM updates, and reporting across
disconnected tools lose time to manual data entry and inconsistent follow-up —
and once AI agents get involved, there's usually no audit trail or approval
step before the AI writes to a live CRM or sends customer communication.

## Solution
An orchestrated multi-agent pipeline (Research → CRM → Reporting) that stages
every external write and requires explicit human approval before executing
it, backed by a RAG knowledge base for grounded, cited answers, and an MCP
server/client layer for interoperability with other AI tools.

## Key Features
- Multi-agent orchestration with retry, timeout, and failure isolation
- Mandatory human-in-the-loop approval before irreversible external actions
- RAG knowledge base (pgvector) with citation-grounded answers
- MCP client + server for tool interoperability
- JWT auth + role-based access control
- Typed integrations: HubSpot, Asana, Slack, Stripe
- Signature-verified webhooks, structured logging, Prometheus metrics, per-call cost tracking
- Fully Dockerized with CI (lint/test/build) on every push

## Tech Stack
Python · FastAPI · LangGraph-compatible orchestration · Anthropic Claude · OpenAI embeddings · PostgreSQL + pgvector · Redis · Celery · Docker · GitHub Actions · MCP

## Architecture Summary
A modular monolith: FastAPI handles HTTP/auth/RBAC, Celery workers execute
agent workflows asynchronously, agents share a typed state object modeled on
LangGraph's state-passing pattern, and irreversible actions are gated behind
a human-approval queue before any integration client is called.

## Business Value
Designed to reduce manual lead-research and CRM-entry work while keeping a
human explicitly in the loop for every external write — giving teams AI-speed
research and reporting without giving up control over what actually gets
written to their CRM.

## GitHub link
[YOUR_GITHUB_URL]/production-ai-automation-platform *(replace with your actual repo URL once pushed)*

## Live Demo
Not publicly deployed yet.

## Demo Video
To be added after implementation walkthrough is recorded.

## Project Category
Capstone Project — Multi-Agent System / Business Automation Platform / RAG Application / MCP Project

## Difficulty
Advanced (Capstone)

## Skills Demonstrated
AI agent orchestration · RAG system design · MCP integration · API security (JWT/RBAC) · human-in-the-loop AI design · third-party API integration · async task processing · observability & cost tracking · Docker/CI-CD · technical documentation
