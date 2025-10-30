# Cookie Monster — Participant README

**Category:** Web

**Difficulty:** Easy

**Target skills:** Client-side tampering, cookies, Base64, web debugging tools

---

## Challenge Overview

Welcome, challenger! In **Cookie Monster** you’ll explore a web application that trusts client-side cookie data for authentication. The server issues a cookie containing user information encoded in Base64. Your goal is to become the `admin` user and retrieve the flag from the admin page.

This challenge emphasizes why client-side data (cookies, localStorage, form inputs) should never be trusted without server-side validation.

---

## Goal

Obtain the flag stored on the admin page by escalating your privileges to `admin` via manipulation of the cookie the application sets.

**Flag format:** `nitc{...}`

---

## How to Access the Challenge

1. Open the web application in your browser (host/port will be provided by event organizers).
2. The home page contains a simple login form. Use it to create or set a username (for exploration).
3. Inspect the cookies your browser receives (DevTools → Application → Cookies) and locate a cookie named `user`.

---

## What to Look For

* The `user` cookie contains an encoded value. Determine its encoding and decode it.
* Look for JSON-like structure inside the decoded cookie (fields such as `username`, `admin` etc.).
* The server appears to decide whether to show the admin page based on the `admin` field in that JSON.

---

## Allowed Tools

You may use any tools typically allowed in CTF events: browser devtools, curl, Burp Suite/OWASP ZAP, Python, command-line utilities (base64, jq), etc.

---

## Hints (Progressive)

1. **Beginner hint:** The cookie value looks like gibberish but is probably a common encoding. Try simple decoders (Base64 is a good starting point).
2. **Intermediate hint:** After decoding you should see a JSON object with a boolean `admin` field. That field likely gates admin access.
3. **Advanced hint:** Try editing the JSON so `"admin": true` and re-encoding the cookie in the same way the server originally encoded it. Then set the modified cookie in your browser and reload.

---

## Example Tools & Commands (suggested)

* Decode with command-line `base64`:

```bash
echo 'COOKIE_VALUE' | base64 --decode
```

* Re-encode edited JSON:

```bash
echo -n '{"username":"guest","admin":true}' | base64
```

* In browser: open DevTools → Application → Cookies → edit the `user` cookie and paste your new Base64 value.

* Alternatively use a proxy (Burp) to intercept the response and modify the `Set-Cookie` header on the fly or modify outgoing requests to include the forged cookie.

---

## What You Should Submit

* The flag string from the admin page.
* A short writeup (1–3 paragraphs) describing the steps you took to find and exploit the vulnerability. Include the decoding/re-encoding steps and the tool(s) you used.

---

## Common Pitfalls

* Some Base64 implementations add newline characters — when re-encoding, ensure you output a compact, single-line Base64 string (use `echo -n` or equivalent).
* Do not include extra whitespace in your JSON payload; the server decodes and parses JSON strictly.
* If the cookie value contains URL-safe Base64 characters (`-` and `_`), use URL-safe Base64 decoding/encoding.

---

## Learning Notes (Post-challenge)

* Never trust client-side data. Any state stored on the client can be altered by an attacker.
* Sensitive authorization or role checks must be enforced server-side using data that the server controls (database, signed tokens, server-side sessions, etc.).
* If you must trust client-held tokens, use a secure, signed format (e.g., properly signed JWTs) and validate signatures server-side.

---

## Scoring

* Full points: retrieving and submitting the correct flag and a short writeup.
* Partial credit (optional): demonstrating the ability to decode/inspect the cookie without gaining admin access.

---

## Contact / Questions

If you encounter any issues with the environment (server unreachable, broken test harness, etc.), contact the CTF organizers. For hints, use the hint system provided during the event.

Good luck — and remember: cookies are tasty, but they’re not to be trusted! 🍪
