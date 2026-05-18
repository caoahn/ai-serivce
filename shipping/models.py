from django.db import models


class Shipment(models.Model):
    STATUS_CREATED = 'CREATED'
    STATUS_PICKING = 'PICKING'
    STATUS_IN_TRANSIT = 'IN_TRANSIT'
    STATUS_DELIVERED = 'DELIVERED'
    STATUS_RETURNED = 'RETURNED'
    STATUS_FAILED = 'FAILED'

    STATUS_CHOICES = (
        (STATUS_CREATED, 'Created'),
        (STATUS_PICKING, 'Picking'),
        (STATUS_IN_TRANSIT, 'In transit'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_RETURNED, 'Returned'),
        (STATUS_FAILED, 'Failed'),
    )

    order = models.OneToOneField('orders.Order', on_delete=models.CASCADE, related_name='shipment')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=STATUS_CREATED)
    carrier = models.CharField(max_length=120, default='Local Courier')
    tracking_code = models.CharField(max_length=120, blank=True)
    shipping_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    address = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Shipment #{self.id} - order {self.order_id}'


class ShippingStatusHistory(models.Model):
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=30, choices=Shipment.STATUS_CHOICES)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
