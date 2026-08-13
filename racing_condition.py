from django.db import transaction
from rest_framework.response import Response
from rest_framework import status


def approve_reward(request, reward_id):
    with transaction.atomic():
        reward = Reward.objects.select_for_update().get(pk=reward_id)
        if reward.status != 'claimed':
            return Response({
                'error': 'not claimable'
            }, status=status.HTTP_400_BAD_REQUEST)

        reward.status = 'processing'
        reward.save(update_fields=['status'])

    result = PaystackService.initiate_transfer(
    amount=reward.amount,
    recipient=reward.paystack_recipient_Code,
    reference='some_generated_reference_id'
    )
    
    reward.status = 'approved'
    reward.transfer_code = result['transfer_code']
    reward.save(update_fields=['status', 'transfer_code'])

    return Response({
        'detail': 'Approved'
    }, status=status.HTTP_200_OK)