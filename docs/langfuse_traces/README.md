# Inspect a live run

1. In the Langfuse project settings, create a key pair. Put the full public and secret keys
   in the local .env file and set LANGFUSE_HOST to the project region.
2. Restart Streamlit, turn off Demo mode and enable the Langfuse checkbox.
3. Run Analyze on synthetic inputs. Check for a tracing warning. A 401 means the
   credentials or regional host need correction.
4. Find the trace ID in the project traces view. Inspect extract_skills, score_gap
   and generate_questions. Expand the model calls to see their inputs and latency.
5. Verify the trace appears remotely before recording. A local ID alone does not
   confirm delivery. Keep credentials and personal data out of recordings.
