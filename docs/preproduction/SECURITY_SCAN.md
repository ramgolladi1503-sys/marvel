# Private repository upload review

A Gitleaks history scan identified two generic-api-key matches in
`docs/preproduction/events/w2-s2/manifest.json` and
`docs/preproduction/events/w2-s3/manifest.json` at line 48 in their historical
commits. Manual inspection confirmed both values are local `sceneKey`
identifiers produced by the capture scripts. They are not credentials.

The raw scan report is retained outside the repository on TradeBot. No
global scanner exclusions were added. Re-run a redacted scan on future
changes and review new findings before uploading.
