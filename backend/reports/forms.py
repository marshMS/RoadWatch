from django import forms


class RejectReportsForm(forms.Form):
    note = forms.CharField(
        label="Note for the reporter",
        widget=forms.Textarea(attrs={"rows": 3, "cols": 60}),
        help_text="Explain what was wrong so they can send a better report next time.",
    )
