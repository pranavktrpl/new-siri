#!/usr/bin/env bash
curl -sS -X POST http://localhost:8000/v1/session/turn \
  -H 'content-type: application/json' \
  -d @fixtures/demo_flow_1_turn.json
