# Particle Budget

Spot expensive particle emitters in Roblox XML exports before a playtest.
This small, offline Python CLI ranks emitters by estimated simultaneous particle count.
It never runs scripts in the export. No packages or Studio plugin required.

## Try it

Use Python 3.10+ in this directory. On Windows replace python with py -3.

    python budget.py example.rbxmx
    python budget.py example.rbxmx --limit 70 --json
    python -m unittest -v

The included synthetic fixture emits 48 particles per second lasting 0.5 to
1.5 seconds. Expect 48 particles on average and 72 if every particle
lives the full 1.5 seconds. The second command deliberately exits with 1.

## Check your own effects

Save an effect or place as XML (.rbxmx or .rbxlx). Pass one or more files.
Use --limit to fail a build if any single file exceeds your chosen long-life
estimate. Exit codes are 0 for success, 1 for over budget and 2 for input errors.
The limit is a team decision. To choose one, profile an effect on your target
device and use that export as a baseline.

    python budget.py splash.rbxmx weather.rbxmx --limit 500

The report lists the largest long-life estimates first. If foam dominates
a splash, try shortening its lifetime before reducing its emission rate.

## Scope

Assumes continuous emission at normal time scale, uniform lifetime and one
copy of each enabled emitter. Disabled emitters contribute zero. This counts
stored emitters including templates. Runtime clones, script bursts, visibility,
texture size, overdraw and engine limits are outside the model. This is an
estimate, not an FPS measurement. Inputs must be UTF-8 XML up to 32 MiB
with explicit Enabled, Lifetime and Rate fields. Binary files are unsupported.

Early release tested with synthetic XML. Reports from real Studio exports are
welcome. Please share minimal anonymized fixtures, never private place files.
For changes, include a test demonstrating the behavior and run the suite.

MIT license. Developed with AI assistance.
