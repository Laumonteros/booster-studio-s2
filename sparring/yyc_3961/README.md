# yyc_3961-style local sparring opponent

This is a replay-inspired benchmark team, not yyc_3961's actual strategy.
Robot #3 defends roughly two meters off its line; #1 and #2 trade
the chase and stagger behind it. On opponent restarts they alternate
who covers the first lane and attack when the referee releases play.
The [first](../../analysis/yyc_3961-c898d46c.md) and
[second](../../analysis/yyc_3961-f3dd1330.md) replay analyses are the
reference; the two matches notably differ in simultaneous ball proximity.

## Run a local benchmark

Prepare the CPU simulator and start an agent-dev container as described in
[NOTES.md](../../NOTES.md). From the repository root, with an existing
`$ARTIFACTS` directory and the container name in `$BUILDER`:

```sh
bash scripts/build_team.sh "$BUILDER" "$ARTIFACTS/main.agent"
bash scripts/build_team.sh "$BUILDER" "$ARTIFACTS/yyc.agent" sparring/yyc_3961
python3 scripts/run_team_batch.py --package "$ARTIFACTS/main.agent" \
  --opponent-package "$ARTIFACTS/yyc.agent" --batch main-vs-yyc \
  --matches 16 --workers 2 --no-capture
python3 scripts/compare_yyc_telemetry.py match-results/sparring-yyc/main-vs-yyc
```

The harness enables `YYC_TELEMETRY_FILE` for the sparring package and
collects the JSONL as `opponent-telemetry.jsonl.gz` in each completed
match directory. Pose, ball position and kick direction use the team's
field coordinates; walk velocity uses robot body coordinates. Commands
are intentions, not proof that the robot moved or touched the ball.
The package and workflow are for local testing only.

The [sample framework](../../sim-3v3-simple-framework) is copied under
its original MIT [license](LICENSE).