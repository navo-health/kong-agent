✅ Cursor Prompt: Implementation Change Plan for Kong Change Processor Revamp

You are an expert Kong Gateway EE declarative config engineer, senior Python system architect, and AI-agent orchestration specialist.
You will design a full Implementation Change Plan to revamp the existing Kong change-processing system.

Below is the context describing the system, the problems, the logic humans normally use, and a fully researched Kong declarative config reference.
Use all of it holistically to produce a complete engineering plan.

1. System Context (Current State)

We are building an AI-driven workflow that:

Reads a client email describing changes to API mappings.

Determines whether this change:

Adds a new service

Removes a service

Modifies an incoming route

Modifies outgoing host/uri

Adds plugins (route / service level)

Determines which declarative YAML file and folder to modify.

Applies the change with minimal diff and high correctness.

Returns the updated YAML and justification.

Current architecture:

A “manager agent”

Sub-agents:

ServicePathfinderAgent

EmailExtractionAgent

KongEditAgent

Tools:

File loader for specific YAML files

Writer for updated config files

Search tools for keywords in multi-folder repo

Goal: multiple small tools, agents use tools, not tools-as-agents.

2. Expected Human Logic (Ground Truth)

Humans determine the correct YAML file / route / service using:

A. Identify intent: Add / Modify / Remove

Based on email text.

B. Identify existing service

Use Kong-Debug response or YAML inspection:

If same incoming host + same incoming base path + same outgoing host+path → modify

If same incoming host + more specific path → new service (child)

If outgoing host+path matches → same service
(services are unique by outgoing host + outgoing URI)

C. Advanced route logic

If a regex route like /uat(n1|n2|n3|n4) exists, and user wants plugin only for /uatn4:

Split into:

/uat(n1|n2|n3)

/uat(n4)

Add plugin only to /uat(n4)

D. Choosing folder

Search all folders for services using same:

Outgoing host

Outgoing base path

Incoming base prefix

Entity names (e.g. “payments”, “loans”, “cards” in folder names)

If multiple candidates → heuristics (path similarity, host similarity)

If none → create new folder

E. Ensure unique names

Service names must be unique per workspace

Route names must be unique

New names follow patterns like <existing>_v2, <service>_<env>, etc.

3. Full Declarative Syntax Reference (You must follow this)

Includes:

_format_version rules (1.1, 2.1, 3.x all valid)

Service definitions and constraints

Route definitions, path rules, regex rules

Plugin scoping logic (service vs route)

Correct route-matching structure

Correct semantic behavior when splitting regex routes

Correct merging of nested routes: and plugins: blocks

4. Your Task

Produce a complete Implementation Change Plan, including:

A. Architecture Refactor Plan

Proposed new folder structure

Agent responsibilities

Tool responsibilities

How agents call tools

How to minimize context tokens (avoid loading entire folder)

How the system will search for correct YAML files

How agents share structured data through a memory or context object

B. Implementation Steps

Step-by-step plan:

Which files to rewrite

Which new directories to create

Which agents need rewrites

What each tool should do

What abstractions to create (e.g., YAML AST, diff engine, route-matching graph)

Error-handling strategy

Testing matrix

C. Data Structures

Define:

ServiceMatchResult

RouteMatchResult

ChangeRequest model

KongEntityGraph model

D. Algorithms

Define the algorithms for:

Fuzzy matching to find correct folder

Longest-prefix matching for incoming paths

Outgoing-host matching

Regex splitting algorithm

YAML merge/diff strategy

Unique name resolver

E. Integration Plan

Explain how:

Manager agent orchestrates calls

Sub-agents isolate responsibility

Tools avoid token overload

Cursor’s filesystem & LLM context are handled efficiently

F. Deliverables

List all files Cursor needs to create or modify.

5. Output Requirements

Produce:

A single structured Implementation Change Plan in markdown

Include diagrams (ASCII is fine)

Include a recommended file tree

Include numbered steps for Cursor to follow

Each section should be directly traceable to code changes Cursor can implement

Use deep technical details

Be exhaustive—nothing should be left ambiguous