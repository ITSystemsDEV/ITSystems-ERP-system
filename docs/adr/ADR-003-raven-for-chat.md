# ADR-003 — Raven for ITS Connect; layer logic in its_erp

Status: Accepted, pending Q6 (does the company use Microsoft Teams?)

## Context
The design requires layered channels (company, leadership, managers, department, project,
direct), membership derived from HR data, restricted posting in #announcements, and ERP record
cards. Raven is Frappe's open-source team-messaging app; it runs on the same site, shares users
and permissions, and supports channels, DMs, threads, document sharing and bots. Building chat
ourselves (realtime, history, files, search, mobile) is large and off-mission.

## Decision
Use Raven's UI and data model for messaging. Implement in `its_erp.its_connect`: the ITS Channel Rule
DocType, membership sync from Employee data, posting restriction (Raven native option if one
exists, else a `before_insert` guard), an ITS Bot user for notifications, and record cards that
respect permissions. Brand Raven to match the design where it supports theming.

## Consequences
+ Much less to build and maintain; upgrades from upstream.
− The custom "Who can see this" panel and exact chat layout in the prototype may not be
  reproducible inside Raven; show that information in channel descriptions instead.
If the company standardises on Microsoft Teams: drop Raven, post ERP notifications to Teams via
an incoming webhook/Graph API, and supersede this ADR.
