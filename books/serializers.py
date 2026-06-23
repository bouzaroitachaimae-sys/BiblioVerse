from rest_framework import serializers
from .models import Book, Category, Review


class CategorySerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()
    class Meta:
        model  = Category
        fields = ['id','name','slug','description','icon','book_count']
    def get_book_count(self, obj):
        return obj.books.count()


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    class Meta:
        model  = Review
        fields = ['id','user','user_name','rating','title','body','created_at']
        read_only_fields = ['id','user','created_at']
    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class BookListSerializer(serializers.ModelSerializer):
    category_name  = serializers.CharField(source='category.name', read_only=True)
    average_rating = serializers.ReadOnlyField()
    review_count   = serializers.ReadOnlyField()
    class Meta:
        model  = Book
        fields = ['id','title','author','category','category_name','cover_image','price_per_day','is_available','is_featured','average_rating','review_count']


class BookDetailSerializer(serializers.ModelSerializer):
    category_name  = serializers.CharField(source='category.name', read_only=True)
    average_rating = serializers.ReadOnlyField()
    review_count   = serializers.ReadOnlyField()
    reviews        = ReviewSerializer(many=True, read_only=True)
    class Meta:
        model  = Book
        fields = ['id','title','author','category','category_name','description','cover_image','isbn','pages','language','price_per_day','is_available','is_featured','average_rating','review_count','reviews','created_at','updated_at']
