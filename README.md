# Event-Driven Azure FinOps & Security Compliance Automation

This repository contains an event-driven **Python Azure Function** triggered by **Azure Event Grid** to automatically remediate newly created Storage Accounts for security compliance and cost optimization (FinOps), alongside Linux operational health-check scripts.

## Event-Driven Governance Flow

```text
New Storage Account Created
          │
          ▼
  Azure Event Grid (Microsoft.Storage.StorageAccountCreated)
          │
          ▼
  Python Azure Function (Managed Identity Auth)
    ├── Security Remediation ──► Disable Public Blob Access + Enforce HTTPS & TLS 1.2
    └── FinOps Cost Policy   ──► Auto-Tier Blobs to Cool (30d) & Archive (90d)
```

## Repository Structure

```text
├── function_app/
│   ├── storage_compliance_handler.py   # Event Grid-triggered Python Azure Function
│   └── requirements.txt                # Azure SDK dependencies (azure-identity, azure-mgmt-storage)
└── scripts/
    └── linux_server_health_check.sh    # Bash script for disk, memory, service checks & log rotation
```

## Key Engineering Highlights
- **Zero-Touch Security Guardrails:** Eliminates misconfigured public storage containers within seconds of creation using `DefaultAzureCredential` (SystemAssigned Managed Identity).
- **Automated Storage FinOps:** Applies lifecycle tiering rules automatically across new storage accounts to reduce long-term blob storage costs.
- **Operational Linux Hygiene:** Provides lightweight Bash diagnostics for disk threshold alerts, log compression, and critical daemon verification.
