"""Authentication forms for the editor login."""

from __future__ import annotations

from django.contrib.auth.forms import AuthenticationForm

_INPUT_CLASSES = (
    "mt-1 block w-full rounded border border-zinc-300 bg-white px-3 py-2 "
    "text-zinc-900 shadow-sm focus:border-zinc-500 focus:outline-none"
)


class DashboardAuthenticationForm(AuthenticationForm):
    """Django's standard authentication form with explicit German labels."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        username = self.fields["username"]
        username.label = "Benutzername"
        username.widget.attrs.update(
            {
                "class": _INPUT_CLASSES,
                "autocomplete": "username",
            }
        )
        password = self.fields["password"]
        password.label = "Passwort"
        password.widget.attrs.update(
            {
                "class": _INPUT_CLASSES,
                "autocomplete": "current-password",
            }
        )
