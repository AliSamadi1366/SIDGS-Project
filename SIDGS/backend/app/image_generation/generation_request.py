"""GenerationRequest of Image Generation. See SDS 5.2.3.

A request is saved in the requests table of the database with its ID, event,
group and status (waiting, running, finished or failed).
"""
WAITING, RUNNING, FINISHED, FAILED = "waiting", "running", "finished", "failed"
