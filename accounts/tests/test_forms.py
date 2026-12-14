from accounts.forms import SignupForm


def test_duplicate_email(owner):
    form = SignupForm(
        dict(
            username="bob",
            email=owner.email.upper(),
            password1="City-1729-river",
            password2="City-1729-river",
        )
    )
    assert not form.is_valid()
    assert "email" in form.errors
