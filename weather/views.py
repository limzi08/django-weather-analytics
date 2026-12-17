from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from .analysis import analyze_weather
from .models import City
from .services import fetch_and_store


def dashboard(request):
    city_id_param = request.GET.get("city_id")
    selected_city_id = int(city_id_param) if city_id_param and city_id_param.isdigit() else None

    cities = City.objects.order_by("name")
    analysis = analyze_weather(city_id=selected_city_id)

    context = {
        "cities": cities,
        "selected_city_id": selected_city_id,
        "analysis": analysis,
    }
    return render(request, "weather/dashboard.html", context)


@require_POST
def refresh(request):
    fetch_and_store(days=90)
    city_id = request.POST.get("city_id")
    if city_id and city_id.isdigit():
        return redirect(f"/?city_id={city_id}")
    return redirect("weather:dashboard")


def api_analysis(request):
    city_id_param = request.GET.get("city_id")
    selected_city_id = int(city_id_param) if city_id_param and city_id_param.isdigit() else None
    data = analyze_weather(city_id=selected_city_id)
    return JsonResponse(data)
