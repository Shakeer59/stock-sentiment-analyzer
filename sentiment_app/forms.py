from django import forms

class StockForm(forms.Form):
    symbol = forms.CharField(label='Stock Name / Symbol', max_length=100,
                             widget=forms.TextInput(attrs={'placeholder': 'e.g. Tesla or TSLA'}))
