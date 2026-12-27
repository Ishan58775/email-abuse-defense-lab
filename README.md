# Email Abuse Defense Lab

A safe, dependency-free study project for practicing email abuse detection and rate limiting. It runs **only on localhost** and is not an email bomber.

## What it includes

- A mock mail API server with per-client rate limits
- A bounded load generator that can only send to `127.0.0.1`
- JSON event logging and live statistics
- Unit tests for allowed, blocked, and reset behavior

## Requirements

- Python 3.9+
- Linux, Kali Linux, or Termux

No external Python packages are required.

## Install on Termux or Kali

```bash
git clone https://github.com/Ishan58775/email-abuse-defense-lab.git
cd email-abuse-defense-lab
python3 mock_mail_server.py
```

Open a second terminal:

```bash
python3 local_load_test.py --requests 20 --interval 0.05
curl http://127.0.0.1:8080/stats
```

Stop the server with `Ctrl+C`.

## Usage

The server listens only on `127.0.0.1:8080`.

Send one mock email:

```bash
curl -X POST http://127.0.0.1:8080/send \
  -H 'Content-Type: application/json' \
  -d '{"from":"lab@example.test","to":"student@example.test","subject":"Test","body":"Local study message"}'
```

Get statistics:

```bash
curl http://127.0.0.1:8080/stats
```

## Safety limits

- Server binding is restricted to loopback.
- Load generator requires a loopback URL.
- Request count is capped at 100.
- No SMTP networking or real email delivery is implemented.
- The default in-memory rate limit is 5 accepted sends per 10-second window.

## Run tests

```bash
python3 -m unittest -v
```

## Learning goals

- Observe HTTP 429 responses
- Inspect per-source counters and window resets
- Add logging, dashboards, or alerting
- Extend the server with authentication or queueing
