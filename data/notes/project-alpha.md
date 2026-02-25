---
title: "Project Alpha — Technical Spec"
tags: [project-alpha, architecture, backend]
priority: high
due: "2026-02-24"
---

# Project Alpha — Technical Spec

## Overview
Project Alpha is a microservices-based backend for real-time event processing.
The system ingests events via Kafka, processes them through a pipeline of
stateless workers, and persists results to PostgreSQL.

## Key Decisions
- **Language**: Python 3.12 with asyncio
- **Message Broker**: Kafka (self-hosted cluster)
- **Database**: PostgreSQL 16 with TimescaleDB extension

## Open TODOs
- [ ] Finalize schema for the `events` table
- [ ] Write integration tests for the Kafka consumer
- [ ] Set up CI/CD pipeline on GitHub Actions
