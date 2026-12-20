from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from kitchen.models import Cook, Dish, DishType, Ingredient


class IndexView(LoginRequiredMixin, TemplateView):
    template_name = "kitchen/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["num_cooks"] = Cook.objects.count()
        context["num_dishes"] = Dish.objects.count()
        context["num_dish_types"] = DishType.objects.count()
        context["num_ingredients"] = Ingredient.objects.count()
        return context
