# forms.py
from django import forms
from .models import Airport

class AirportRouteForm(forms.Form):
    # Field to enter the specific code for the airport
    airport_code = forms.CharField(label="Airport code", max_length=10)

    # Dropdown to select an existing airport as the starting point
    parent = forms.ModelChoiceField(
        queryset=Airport.objects.all(),
        empty_label="-------"
    )

    # Field to input the travel time for this route
    duration = forms.IntegerField()