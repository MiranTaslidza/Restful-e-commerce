from django import forms


class BlockUserForm(forms.Form):
    reason = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Enter the reason for blocking...',
        }),
    )


class UnblockUserForm(forms.Form):
    reason = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Enter the reason for unblocking...',
        }),
    )