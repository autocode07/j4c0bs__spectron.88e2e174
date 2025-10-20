# -*- coding: utf-8 -*-

from typing import Any, Dict, Generator, List, Optional, Tuple, Union


def pk(parent: Optional[Union[Tuple[str], List[str]]], key: str) -> Tuple[str]:
    """Construct chained parent key as list of strings."""

    if parent:
        return tuple((*parent, key))
    return tuple((key,))


def terminal(v: Any) -> bool:
    """Detect terminal key ending in type other than non-empty dict or list."""

    if isinstance(v, (dict, list)):
        if v:
            return False
    return True


def extract_terminal_keys(
    d: Dict, parent: Optional[List[str]] = None
) -> Generator[Tuple[Tuple[str], Dict], None, None]:
    """Get parent keys that reference a value or no other keys."""

    if isinstance(d, dict):
        for k, v in d.items():
            parent_key = pk(parent, k)
            if terminal(v):
                if isinstance(v, list):
                    yield pk(parent_key, "[array]"), None
                else:
                    yield parent_key, v
            else:
                yield from extract_terminal_keys(v, parent_key)
    elif isinstance(d, list):
        if d:
            for item in d:
                parent_key = pk(parent, "[array]")
                yield from extract_terminal_keys(item, parent_key)
        else:
            parent_key = pk(parent, "[array]")
            yield parent_key, None
    else:
        yield parent, d


# Create Dict --------------------------------------------------------------------------


def split_key(parent_key: List[str]) -> List[List[str]]:
    """Split group key into parts."""

    key_parts = []
    while parent_key:
        key_parts.append(parent_key)
        parent_key = parent_key[:-1]
    return key_parts[::-1]


def construct_branch(d: Dict, loc: Dict, group_key: Tuple[str], is_dict: bool=False, key_val=None):
    """Construct dict branch from terminal parent key."""
    
    current_d = d
    current_loc = loc
    
    # Navigate through the path, creating intermediate dictionaries as needed
    for i, key in enumerate(group_key):
        if key == "[array]":
            # Handle array case - we don't create a key for arrays
            # but we need to ensure we're in the right structure
            continue
            
        if i == len(group_key) - 1:
            # This is the final key, set the value
            if is_dict and key_val is not None:
                current_d[key] = key_val
                current_loc[key] = key_val
            else:
                current_d[key] = key_val
                if key_val is not None:
                    current_loc[key] = key_val
        else:
            # This is an intermediate key, ensure there's a dict to navigate into
            if key not in current_d:
                current_d[key] = {}
                current_loc[key] = {}
            
            current_d = current_d[key]
            current_loc = current_loc[key]


def reconstruct_dict(key_store: Dict) -> Dict:
    """Construct dict from key store."""

    d, loc = {}, {}

    for group_key, field in sorted(key_store.items(), key=lambda t: t[0]):

        val = field.max_value
        is_dict = isinstance(val, dict)
        if val == []:
            val = None

        construct_branch(d, loc, group_key, is_dict=is_dict, key_val=val)

    return d, loc
