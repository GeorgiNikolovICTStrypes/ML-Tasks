from pastes.visibility import may_read

def test_unlisted_needs_direct_link_for_non_author():
    assert may_read('UNLISTED', is_author=False, is_expired=False, direct_link=True)
    assert not may_read('UNLISTED', is_author=False, is_expired=False, direct_link=False)

def test_private_is_visible_only_to_author():
    assert may_read('PRIVATE', is_author=True, is_expired=False, direct_link=True)
    assert not may_read('PRIVATE', is_author=False, is_expired=False, direct_link=True)

def test_expired_paste_is_not_readable_even_by_author():
    assert not may_read('PUBLIC', is_author=True, is_expired=True, direct_link=True)
