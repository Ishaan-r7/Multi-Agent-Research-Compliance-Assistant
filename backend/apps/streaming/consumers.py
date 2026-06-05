import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer


class JobStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.job_id = self.scope["url_route"]["kwargs"]["job_id"]
        self.group_name = f"job_{self.job_id}"
        self.user = self.scope["user"]

        if not self.user or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        job_accessible = await self._check_job_access()
        if not job_accessible:
            await self.close(code=4003)
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        status = await self._get_job_status()
        await self.send(
            text_data=json.dumps(
                {
                    "type": "connection_established",
                    "job_id": self.job_id,
                    "current_status": status,
                }
            )
        )

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        pass

    async def agent_update(self, event):
        await self.send(text_data=json.dumps(event["payload"]))

    @database_sync_to_async
    def _check_job_access(self):
        from django.contrib.auth.models import AnonymousUser

        from apps.jobs.models import ResearchJob

        user = self.user
        if isinstance(user, AnonymousUser):
            return False
        if user.role in ("reviewer", "admin"):
            return ResearchJob.objects.filter(id=self.job_id).exists()
        return ResearchJob.objects.filter(id=self.job_id, user=user).exists()

    @database_sync_to_async
    def _get_job_status(self):
        from apps.jobs.models import ResearchJob

        try:
            return ResearchJob.objects.get(id=self.job_id).status
        except ResearchJob.DoesNotExist:
            return "unknown"
