from django.db import models


class UserBehavior(models.Model):
    ACTION_VIEW = 'view'
    ACTION_CLICK = 'click'
    ACTION_SEARCH = 'search'
    ACTION_ADD_TO_CART = 'add_to_cart'
    ACTION_PURCHASE = 'purchase'
    ACTION_REMOVE_FROM_CART = 'remove_from_cart'

    ACTION_CHOICES = (
        (ACTION_VIEW, 'View'),
        (ACTION_CLICK, 'Click'),
        (ACTION_SEARCH, 'Search'),
        (ACTION_ADD_TO_CART, 'Add to cart'),
        (ACTION_PURCHASE, 'Purchase'),
        (ACTION_REMOVE_FROM_CART, 'Remove from cart'),
    )

    user_id = models.PositiveIntegerField(db_index=True)
    product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='behaviors')
    action = models.CharField(max_length=40, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField()
    session_id = models.CharField(max_length=120, blank=True)
    search_keyword = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user_id', 'action']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        product_id = self.product_id or '-'
        return f'{self.user_id} {self.action} {product_id}'

# Create your models here.
