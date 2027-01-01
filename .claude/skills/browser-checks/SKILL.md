---
name: browser-checks
description: Chrome browser rules (mcp__claude-in-chrome__* tools): loading the tools, tab choice, window size, scrolling, failures, closing. Load before the first Chrome step; it replaces anthropic-skills:chrome-browser wherever the two differ.
---

This is the one browser skill to follow. Where `anthropic-skills:chrome-browser` says something else (it opens a fresh tab per conversation), this file wins.

## Loading the tools

When the Chrome tools are deferred, load every one the task needs in a single ToolSearch call (`select:` takes a comma-separated list): `tabs_context_mcp`, `navigate`, `computer`, `find`, `browser_batch`, `tabs_close_mcp`, plus `javascript_tool` or `read_console_messages` when the task needs them. Batch predictable steps (navigate, wait, click, screenshot) in one `browser_batch` call.

`find` is its own tool, not a `computer` action. In a batch, call it as `{"name":"find","input":{"query":…,"tabId":…}}`; a `computer` action of `find` fails the batch.

## Local files

Chrome can't open `file://` URLs. To view a local HTML file such as a prototype, serve its folder with `python3 -m http.server <port> --bind 127.0.0.1 --directory <folder>` in the background and navigate to `http://127.0.0.1:<port>/<file>`. Stop the server when the check ends.

## Window size

Leave the Chrome window size alone: `resize_window` resizes the user's whole window, not just your tab.

Resize only for a check about phones: record the size first and restore it after (a project's `ui-check` skill has the steps).

## Tab choice

First call `tabs_context_mcp`, at the start of every check, including a later check in the same session after you closed the earlier tab. Pass only a `tabId` that call returned (never `0` or an ID from a closed tab). Then reuse a tab already in the group: one on the target site, or a blank New Tab. Open a new tab only when none fits. Tabs holding other pages stay as they are.

## Scrolling and clicking

Apps often scroll an inner container, so `window.scrollBy` may do nothing. Scroll with the computer `scroll` action at a point inside the content, or call `scrollIntoView` on the target element.

After any scroll or navigation, take a screenshot before clicking: coordinates from an earlier screenshot point at whatever moved there.

## Waiting

A computer `wait` action takes at most 10 seconds; a longer duration fails the action and every action after it in the batch. To wait longer for a page, poll instead: a short `wait`, then a quick check for the element or text you need, repeated. Keep one `javascript_exec` call short too: a script that sleeps across a navigation times out or loses its tab.

## When it fails

After 2 or 3 failed tries at the same action (no response, a click that does nothing, a page that will not load), stop and tell the user what you tried and what happened, then ask how to go on.

## Closing

When a check ends or stops, close the tabs you created and leave reused tabs open.
