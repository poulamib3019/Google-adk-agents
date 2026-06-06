# Workflows template

Single-feature workflow: run a BigQuery stored procedure then publish a completion event. Adjust `params:` and step list for your plan.

Deploy with: `gcloud workflows deploy <name> --source=workflow.yaml --location=$REGION`.
