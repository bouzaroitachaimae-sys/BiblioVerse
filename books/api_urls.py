from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookViewSet, CategoryViewSet, ReviewViewSet

router = DefaultRouter()
router.register('books',      BookViewSet,     basename='book')
router.register('categories', CategoryViewSet, basename='category')
router.register('reviews',    ReviewViewSet,   basename='review')

urlpatterns = [path('', include(router.urls))]
