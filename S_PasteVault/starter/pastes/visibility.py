from typing import Literal

Visibility = Literal['PUBLIC', 'UNLISTED', 'PRIVATE']

def may_read(visibility: Visibility, *, is_author: bool, is_expired: bool, direct_link: bool) -> bool:
    """Implement paste visibility independent of database and HTTP code."""
    if is_expired:
        return False
    if is_author:
        return True
    if visibility=='PRIVATE':
        return False
    if visibility == "UNLISTED":
        if direct_link:
            return True
        return False
    return True