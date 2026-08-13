from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from rewards.models import Reward
import logging


logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = "Audit rewards that have been claimed for more than 7days"

    def add_arguments(self, parser):
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Mark stale rewards as expired'
        )


    def handle(self, *args, **options):
        fix = options['fix']
        now = timezone.now()
        seven_days_back = now - timedelta(days=7)

        stale_rewards = Reward.objects.filter(
            status='claimed',
            claimed_at__lt=seven_days_back
        )
        total_stale_rewards = stale_rewards.count()

        self.stdout.write(f'A total of {total_stale_rewards} stale rewards found')

        stale_rewards_broken_down = (
            stale_rewards
            .values('reward_type')
            .annotate(count=Count('id'))
            .order_by('reward_type')
        )

        for item in stale_rewards_broken_down:
            self.stdout.write(f"{item['reward_type']}: {item['count']}")

        # if flag --fix is not passed as argument
        if not fix:
            self.stdout.write(
                self.style.SUCCESS('Dry run complete, No changes were made')
                )
            return

        expired_at = timezone.now()
        expired_count = 0

        with transaction.atomic():
            for reward in stale_rewards.iterator():
                updated = Reward.objects.filter(
                    pk=reward.pk,
                    status='claimed'
                ).update(
                    status='expired',
                    expires_at=expired_at
                )

                if updated:
                    expired_count += 1
                    logger.info('Expired stale reward ID=%s', reward.id)

        self.stdout.write(
            self.style.SUCCESS(f'Total expired stale rewards: {expired_count}')
        )
