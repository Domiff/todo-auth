from backend.admin.base import BaseAdmin
from backend.outbox.models import Outbox


class OutboxAdmin(BaseAdmin, model=Outbox):
    can_create = False
    can_edit = False
    can_delete = False

    column_list = [
        Outbox.id,
        Outbox.event_type,
        Outbox.routing_key,
        Outbox.processed_at,
        Outbox.created_at,
    ]
    column_details_list = [
        Outbox.id,
        Outbox.event_type,
        Outbox.routing_key,
        Outbox.payload,
        Outbox.processed_at,
        Outbox.created_at,
        Outbox.updated_at,
    ]
    column_labels = {
        Outbox.id: "ID",
        Outbox.event_type: "Event type",
        Outbox.routing_key: "Routing key",
        Outbox.payload: "Payload",
        Outbox.processed_at: "Processed at",
        Outbox.created_at: "Created at",
        Outbox.updated_at: "Updated at",
    }
    column_searchable_list = [
        Outbox.event_type,
        Outbox.routing_key,
    ]
    column_sortable_list = [
        Outbox.id,
        Outbox.event_type,
        Outbox.processed_at,
        Outbox.created_at,
    ]

    icon = "fa-solid fa-paper-plane"
    category = "Messaging"
    category_icon = "fa-solid fa-share-nodes"

    name = "Outbox event"
    name_plural = "Outbox"
