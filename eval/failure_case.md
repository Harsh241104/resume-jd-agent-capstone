# Case 03 | React extraction

The resume and job description both list React, TypeScript, CSS and HTML.
Expected coverage was 4/4. The model extracted React from the resume but
returned JavaScript in its place for the job description. This produced 3/4
coverage and an incorrect JavaScript gap. See case-03 in results.json.

The scorer correctly compared the extracted sets. Treating React and JavaScript
as synonyms would hide real gaps. A future extraction check could require a
supporting quote for each skill and retry unsupported substitutions. This
failure remains in the reported evaluation.

## Runtime and observability

The original local run spent minutes generating intermediate reasoning.
The current Qwen3 configuration sets reasoning=False. The evaluation records
per-case timings including queue time. The Langfuse 5 callback now takes the
public key after client initialization. A separate synthetic case-01 trace
was verified in Langfuse with three ChatOllama observations.
