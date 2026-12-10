import json
import logging
import azure.functions as func
from azure.identity import DefaultAzureCredential
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.storage.models import (
    StorageAccountUpdateParameters,
    ManagementPolicySchema,
    ManagementPolicyRule,
    ManagementPolicyDefinition,
    ManagementPolicyAction,
    ManagementPolicyBaseBlob,
    DateAfterModification,
    ManagementPolicyFilter,
)

app = func.FunctionApp()


@app.event_grid_trigger(arg_name="event")
def enforce_storage_compliance(event: func.EventGridEvent):
    data = event.get_json()
    resource_id = event.subject  # /subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.Storage/storageAccounts/{name}
    logging.info("Processing StorageAccountCreated event for: %s", resource_id)

    parts = resource_id.split("/")
    subscription_id = parts[2]
    resource_group = parts[4]
    account_name = parts[8]

    credential = DefaultAzureCredential()
    storage_client = StorageManagementClient(credential, subscription_id)

    # 1. Enforce Security Compliance: Disable public blob access & require HTTPS
    storage_client.storage_accounts.update(
        resource_group_name=resource_group,
        account_name=account_name,
        parameters=StorageAccountUpdateParameters(
            allow_blob_public_access=False,
            enable_https_traffic_only=True,
            minimum_tls_version="TLS1_2",
        ),
    )
    logging.info("Disabled public blob access and enforced TLS 1.2 on %s", account_name)

    # 2. Enforce FinOps Lifecycle Tiering: Cool after 30 days, Archive after 90 days
    policy = ManagementPolicySchema(
        rules=[
            ManagementPolicyRule(
                enabled=True,
                name="finops-auto-tiering",
                type="Lifecycle",
                definition=ManagementPolicyDefinition(
                    actions=ManagementPolicyAction(
                        base_blob=ManagementPolicyBaseBlob(
                            tier_to_cool=DateAfterModification(days_after_modification_greater_than=30),
                            tier_to_archive=DateAfterModification(days_after_modification_greater_than=90),
                        )
                    ),
                    filters=ManagementPolicyFilter(blob_types=["blockBlob"]),
                ),
            )
        ]
    )

    storage_client.management_policies.create_or_update(
        resource_group_name=resource_group,
        account_name=account_name,
        management_policy_name="default",
        policy=policy,
    )
    logging.info("Applied FinOps lifecycle tiering policy on %s", account_name)
