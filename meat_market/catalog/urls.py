from django.urls import path
from . import views as v
urlpatterns = [path("", v.home, name="home"), path("api/species/", v.species_api, name="species_api"),
 path("product/<int:pk>/", v.product_detail, name="product"), path("api/price/<int:pk>/", v.price_api, name="price_api"),
 path("product/<int:pk>/review/", v.add_review, name="add_review")]
