import re
from django.urls import reverse


def test_login(client, owner):
    url = reverse("login")
    assert (
        client.post(url, {"username": owner.username, "password": "bad"})
        .context["form"]
        .errors
    )
    assert "_auth_user_id" not in client.session
    assert (
        client.post(
            url, {"username": owner.username, "password": "City-1729-river"}
        ).status_code
        == 302
    )
    assert client.session["_auth_user_id"] == str(owner.pk)
    assert client.post(reverse("logout")).status_code == 302
    assert "_auth_user_id" not in client.session


def test_profile(authenticated_client, owner, other):
    data = dict(
        username="replacement",
        display_name="Анна",
        email="office@example.org",
        is_staff=True,
    )
    assert (
        authenticated_client.post(reverse("profile"), data).status_code == 302
    )
    owner.refresh_from_db()
    other.refresh_from_db()
    assert owner.username == "anna" and not owner.is_staff
    assert owner.display_name == "Анна" and owner.email == data["email"]
    assert other.display_name == ""


def test_password_change(authenticated_client, owner):
    data = dict(
        old_password="City-1729-river",
        new_password1="Other-6821-road",
        new_password2="Other-6821-road",
    )
    assert authenticated_client.post(
        reverse("password_change"), data
    ).url == reverse("password_change_done")
    owner.refresh_from_db()
    assert owner.check_password(data["new_password1"])
    assert authenticated_client.get(reverse("profile")).status_code == 200


def test_reset(client, owner, mailoutbox):
    url = reverse("password_reset")
    assert client.post(url, {"email": "nobody@example.org"}).url == reverse(
        "password_reset_done"
    )
    assert not mailoutbox
    client.post(url, {"email": owner.email})
    assert len(mailoutbox) == 1 and mailoutbox[0].to == [owner.email]
    link = re.search(r"http://testserver(/\S+)", mailoutbox[0].body)[1]
    change = client.get(link).url
    password = "New-1055-river"
    assert client.post(
        change, dict(new_password1=password, new_password2=password)
    ).url == reverse("password_reset_complete")
    owner.refresh_from_db()
    assert owner.check_password(password)
    assert not client.get(link).context["validlink"]
