# Observed live examples

## Task 1

| Complaint | Observed category | Observed priority |
|---|---|---|
| Motor wiring smoking and machine stopped | Electrical | High |
| Motor bearing producing unusual noise and excessive vibration | Mechanical | Medium |
| Temperature sensor displaying incorrect readings, machine operating normally | Sensor | Medium |
| Machine behaving strangely with no specific identified fault | Unknown | Medium |
| Routine motor inspection, normal operation, no reported faults | Mechanical | Low |

All five records were returned by the history command. See task1_live_output.json for the complete observed data, including reasons and UTC timestamps.

## Task 4

| Question | Observed cited IDs | Outcome |
|---|---|---|
| What information should be recorded for a motor temperature complaint? | motor.txt#2 | Supported |
| What information should be recorded when a pump leak is reported? | pump.txt#1 | Supported |
| What information is included in sensor calibration records? | sensor.txt#1, sensor.txt#2 | Supported |
| What is the maximum operating pressure of pump model ABC? | None | Abstained |

See task4_live_output.json for four recorded live responses, with retrieved passages and scores. The scores are cosine similarities, not accuracy estimates.

The live JSON examples were transcribed from the actual terminal outputs shared during verification on 25–26 December 2026. Model wording and retrieval may vary on subsequent runs. Existing fixture JSON files are mocked sample outputs.
