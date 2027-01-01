from backend.app.core.security import hash_password, verify_password


def test_hash_is_not_the_password():
    assert hash_password("alpha") != "alpha"


password = "rayyan124"
def test_same_pass_gives_different_hash():
    assert hash_password(password) != hash_password(password)


def test_correct_password_pass_wrong_password_fail():
    hash = hash_password(password)
    assert verify_password(password,hash)
    assert not verify_password("nope",hash)

