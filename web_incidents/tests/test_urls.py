import pytest
from django.urls import resolve, reverse


@pytest.mark.parametrize(
    "name,args,path",
    [
        ("sql_list", [], "sql/"),
        ("incident_detail", [8], "8/"),
        ("edit", [8], "8/edit/"),
        ("cancel", [8], "8/cancel/"),
        ("create", [], "new/"),
    ],
)
def test_routes(name, args, path):
    name = "web_incidents:" + name
    url = reverse(name, args=args)
    assert url == "/incidents/" + path
    assert resolve(url).view_name == name
