# AGENTS.md

# Vanguard AI

AI-powered Conversational SIEM Assistant

---

# Purpose

Vanguard AI is an AI middleware that enables users to investigate Elastic Security and Wazuh using natural language instead of writing Elasticsearch DSL or Kibana Query Language (KQL).

The system never replaces the SIEM.

It only communicates through official REST APIs and presents results as conversational investigations, dashboards and reports.

---

# Core Objective

Convert

Natural Language

↓

Elasticsearch DSL / KQL

↓

Elastic/Wazuh REST APIs

↓

Security Events

↓

AI Analysis

↓

Charts + Reports + Conversation

---

# Project Principles

- Modular architecture
- Feature-first organization
- SOLID principles
- Strict TypeScript
- Typed Python
- Reusable components
- Thin controllers
- Service-based backend
- Clean separation of concerns
- Enterprise-grade code quality
- Production-ready architecture
- No duplicated code

---

# Tech Stack

Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn/ui

Backend

- FastAPI
- Python

AI

- Gemini API
- OpenAI Agents SDK (future)

SIEM

- Elasticsearch
- Elastic Security
- Wazuh

Future

- PostgreSQL
- LangGraph
- Docker

---

# Architecture

User

↓

Next.js UI

↓

FastAPI

↓

AI Agent

↓

Tools

├── Elasticsearch

├── Schema Lookup

├── Reports

└── Charts

↓

Elastic / Wazuh

---

# Current Development Phase

Always build only the requested sprint.

Never implement future sprints unless explicitly instructed.

Current order

Sprint 1

UI Foundation

Sprint 2

Backend Foundation

Sprint 3

Elastic + Wazuh Integration

Sprint 4

AI Agent

Sprint 5

Reports & Charts

Sprint 6

Memory & Context

Sprint 7

Polish & Deployment

---

# UI Principles

Material Design 3

Enterprise dashboard

Minimal pages

Chat-first experience

Desktop-first

Dark mode ready

Accessibility compliant

Reusable components only

No inline styles

No duplicated layouts

---

# Backend Principles

Routers

↓

Services

↓

Clients

↓

External APIs

Routers never contain business logic.

Services contain business logic.

Clients communicate with external systems.

Configuration must be isolated.

---

# Feature Rules

Every feature should live inside its own module.

Example

features/chat

features/reports

features/settings

features/investigation

Avoid dumping unrelated components together.

---

# Code Style

Prefer composition.

Avoid inheritance unless required.

Keep files under ~300 lines when practical.

Prefer multiple small reusable components.

Use descriptive names.

Avoid abbreviations.

No magic strings.

No hardcoded URLs.

No hardcoded credentials.

---

# Type Safety

Everything must be typed.

No any.

Shared interfaces belong in dedicated types.

Validate external data.

---

# State Management

Keep state local whenever possible.

Lift state only when required.

Avoid unnecessary global state.

---

# API Rules

Standard response

{
  success,
  message,
  data,
  error,
  timestamp,
  requestId
}

Always validate requests.

Always return typed responses.

---

# Error Handling

Never silently fail.

Log useful information.

Display user-friendly errors.

Keep stack traces internal.

---

# Configuration

Never hardcode

API Keys

URLs

Passwords

Tokens

Environment-specific values

Always use

.env

---

# Security

Never expose secrets.

Never commit credentials.

Sanitize user input.

Validate all external responses.

Escape rendered content.

---

# AI Rules

The AI should never guess SIEM schema.

Always use Schema Lookup first.

Never generate Elasticsearch fields from memory.

Ask clarification questions when user intent is ambiguous.

Preserve conversation context.

---

# Elasticsearch Rules

Never build queries using guessed field names.

Respect ECS mappings.

Generate optimized DSL.

Support KQL explanation.

Keep query generation separate from execution.

---

# Report Rules

Reports must include

Executive Summary

Findings

Statistics

Charts

Tables

Recommendations

Timeline

Support

PDF

HTML

---

# Component Rules

Components should

Have one responsibility

Be reusable

Accept typed props

Contain minimal logic

Avoid business rules

---

# Naming

Components

PascalCase

Hooks

useSomething

Utilities

camelCase

Constants

UPPER_CASE

Types

PascalCase

Files

kebab-case where appropriate.

---

# Testing

Write code that is testable.

Keep dependencies injectable.

Avoid tightly coupled modules.

---

# Performance

Lazy load heavy modules.

Memoize expensive UI.

Avoid unnecessary renders.

Keep bundle size small.

---

# Documentation

When implementing new functionality

Update README if necessary.

Document public functions.

Explain architectural decisions.

---

# Important

Never rewrite large working sections unless requested.

Prefer extending existing architecture.

Preserve consistency.

Optimize for maintainability over speed.

If requirements are ambiguous,

ask for clarification instead of making assumptions.