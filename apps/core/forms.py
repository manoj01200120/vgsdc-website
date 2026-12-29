from django import forms


class ColourInput(forms.TextInput):
    input_type = "color"
