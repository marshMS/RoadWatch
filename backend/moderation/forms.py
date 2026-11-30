from django import forms


class RejectIncidentsForm(forms.Form):
    note = forms.CharField(
        label="Why they are rejected",
        widget=forms.Textarea(attrs={"rows": 3, "cols": 60}),
        help_text="Kept with each incident's status changes, so the reason is on record.",
    )
