from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from kitchen.forms import DishForm
from kitchen.models import Dish, DishType, Ingredient

Cook = get_user_model()


class KitchenAuthAndViewsTests(TestCase):
    def setUp(self):
        self.user = Cook.objects.create_user(
            username="chef_test",
            password="StrongPassword123!",
            years_of_experience=4,
        )
        self.dish_type = DishType.objects.create(name="Main Course")
        self.ingredient = Ingredient.objects.create(name="Tomato")
        self.dish = Dish.objects.create(
            name="Margherita",
            description="Classic dish",
            price=Decimal("12.50"),
            dish_type=self.dish_type,
        )
        self.dish.ingredients.add(self.ingredient)

    def test_login_required_redirects(self):
        for url_name in [
            "kitchen:index",
            "kitchen:dish-list",
            "kitchen:dish-type-list",
            "kitchen:ingredient-list",
            "kitchen:cook-list",
        ]:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302)

    def test_authenticated_pages_load(self):
        self.client.force_login(self.user)
        urls = [
            reverse("kitchen:index"),
            reverse("kitchen:dish-list"),
            reverse("kitchen:dish-detail", args=[self.dish.pk]),
            reverse("kitchen:dish-type-list"),
            reverse("kitchen:ingredient-list"),
            reverse("kitchen:cook-list"),
            reverse("kitchen:cook-detail", args=[self.user.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)

    def test_search_dishes(self):
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("kitchen:dish-list"), {"query": "Margh"}
        )
        self.assertContains(response, "Margherita")
        empty_response = self.client.get(
            reverse("kitchen:dish-list"), {"query": "Nope"}
        )
        self.assertNotContains(empty_response, "Margherita")

    def test_toggle_assign_cook(self):
        self.client.force_login(self.user)
        toggle_url = reverse("kitchen:toggle-cook", args=[self.dish.pk])

        self.client.post(toggle_url)
        self.assertIn(self.user, self.dish.cooks.all())

        self.client.post(toggle_url)
        self.assertNotIn(self.user, self.dish.cooks.all())

    def test_crud_dish_type(self):
        self.client.force_login(self.user)
        create_resp = self.client.post(
            reverse("kitchen:dish-type-create"),
            {"name": "Desserts"},
        )
        self.assertEqual(create_resp.status_code, 302)
        dessert = DishType.objects.get(name="Desserts")

        update_resp = self.client.post(
            reverse("kitchen:dish-type-update", args=[dessert.pk]),
            {"name": "Pastry"},
        )
        self.assertEqual(update_resp.status_code, 302)
        dessert.refresh_from_db()
        self.assertEqual(dessert.name, "Pastry")

        delete_resp = self.client.post(
            reverse("kitchen:dish-type-delete", args=[dessert.pk]),
        )
        self.assertEqual(delete_resp.status_code, 302)
        self.assertFalse(DishType.objects.filter(pk=dessert.pk).exists())


class KitchenRulesTests(TestCase):
    def setUp(self):
        self.cook = Cook.objects.create_user(
            username="cook", password="Pass12345!x"
        )
        self.staff = Cook.objects.create_user(
            username="boss", password="Pass12345!x", is_staff=True
        )
        self.dish_type = DishType.objects.create(name="Soup")
        self.dish = Dish.objects.create(
            name="Borscht", price=Decimal("5.00"), dish_type=self.dish_type
        )
        self.client.force_login(self.cook)

    def test_type_with_dishes_is_not_deleted(self):
        url = reverse("kitchen:dish-type-delete", args=[self.dish_type.pk])
        self.client.post(url)
        self.assertTrue(Dish.objects.filter(pk=self.dish.pk).exists())

    def test_pagination_keeps_query(self):
        for number in range(9):
            Ingredient.objects.create(name=f"salt {number}")
        url = reverse("kitchen:ingredient-list")
        response = self.client.get(url, {"query": "salt"})
        self.assertContains(response, "?page=2&query=salt")

    def test_regular_cook_cannot_manage_others(self):
        for url in [
            reverse("kitchen:cook-create"),
            reverse("kitchen:cook-update", args=[self.staff.pk]),
            reverse("kitchen:cook-delete", args=[self.staff.pk]),
        ]:
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_cook_can_edit_own_experience(self):
        url = reverse("kitchen:cook-update", args=[self.cook.pk])
        self.client.post(url, {"years_of_experience": 7})
        self.cook.refresh_from_db()
        self.assertEqual(self.cook.years_of_experience, 7)

    def test_staff_can_create_and_delete_cook(self):
        self.client.force_login(self.staff)
        self.client.post(
            reverse("kitchen:cook-create"),
            {
                "username": "new",
                "password1": "Str0ng-pass-99",
                "password2": "Str0ng-pass-99",
                "years_of_experience": 1,
            },
        )
        new_cook = Cook.objects.get(username="new")
        self.client.post(reverse("kitchen:cook-delete", args=[new_cook.pk]))
        self.assertFalse(Cook.objects.filter(username="new").exists())

    def test_toggle_cook_rejects_get(self):
        url = reverse("kitchen:toggle-cook", args=[self.dish.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertFalse(self.dish.cooks.exists())

    def test_ingredient_update_and_delete(self):
        item = Ingredient.objects.create(name="Beet")
        url = reverse("kitchen:ingredient-update", args=[item.pk])
        self.client.post(url, {"name": "Dill"})
        item.refresh_from_db()
        self.assertEqual(item.name, "Dill")
        self.client.post(reverse("kitchen:ingredient-delete", args=[item.pk]))
        self.assertFalse(Ingredient.objects.filter(pk=item.pk).exists())

    def test_dish_form_requires_price(self):
        form = DishForm(data={"name": "X", "dish_type": self.dish_type.pk})
        self.assertIn("price", form.errors)

    def test_ingredient_create(self):
        url = reverse("kitchen:ingredient-create")
        self.client.post(url, {"name": "Garlic"})
        self.assertTrue(Ingredient.objects.filter(name="Garlic").exists())
