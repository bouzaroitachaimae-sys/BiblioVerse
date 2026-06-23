from rest_framework import serializers
from django.utils import timezone
from .models import Rental, Reservation
from books.serializers import BookListSerializer


class RentalSerializer(serializers.ModelSerializer):
    book_detail   = BookListSerializer(source='book', read_only=True)
    total_price   = serializers.ReadOnlyField()
    duration_days = serializers.ReadOnlyField()
    user_name     = serializers.SerializerMethodField()

    class Meta:
        model  = Rental
        fields = ['id','user','user_name','book','book_detail','start_date','end_date','returned_at','status','total_price','duration_days','created_at']
        read_only_fields = ['id','user','status','returned_at','created_at']

    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    def validate(self, attrs):
        start = attrs.get('start_date')
        end   = attrs.get('end_date')
        book  = attrs.get('book')
        if start and end and end <= start:
            raise serializers.ValidationError('La date de retour doit être après la date de début.')
        if start and start < timezone.now().date():
            raise serializers.ValidationError('La date de début ne peut pas être dans le passé.')
        if book and not book.is_available:
            raise serializers.ValidationError('Ce livre n\'est pas disponible.')
        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        book = validated_data['book']
        book.is_available = False
        book.save(update_fields=['is_available'])
        return super().create(validated_data)


class ReservationSerializer(serializers.ModelSerializer):
    book_detail = BookListSerializer(source='book', read_only=True)
    user_name   = serializers.SerializerMethodField()

    class Meta:
        model  = Reservation
        fields = ['id','user','user_name','book','book_detail','reserved_for_date','status','created_at']
        read_only_fields = ['id','user','status','created_at']

    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
