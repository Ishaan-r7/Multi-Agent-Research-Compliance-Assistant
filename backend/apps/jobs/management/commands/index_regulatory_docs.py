from django.core.management.base import BaseCommand

from agents.tools.regulatory_loader import index_all_regulatory_sources


class Command(BaseCommand):
    help = "Download and index HIPAA, SOC2, and GDPR regulatory documents into domain_chunks"

    def handle(self, *args, **options):
        self.stdout.write("Starting regulatory document indexing...")
        index_all_regulatory_sources()
        self.stdout.write(self.style.SUCCESS("Done."))
