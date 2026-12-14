def test_password(owner):
    assert owner.password != "City-1729-river"
    assert owner.check_password("City-1729-river")
    assert not owner.check_password("wrong")
