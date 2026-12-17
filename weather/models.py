from django.db import models


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    latitude = models.FloatField()
    longitude = models.FloatField()

    def __str__(self):
        return self.name


class WeatherRecord(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="records")
    date = models.DateField()
    temp_mean = models.FloatField(null=True)
    temp_max = models.FloatField(null=True)
    temp_min = models.FloatField(null=True)
    precipitation = models.FloatField(null=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(fields=["city", "date"], name="uniq_city_date"),
        ]