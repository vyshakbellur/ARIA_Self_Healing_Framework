"""Immutable, bounded JSON text pages of an approved observation document only."""
import hashlib
import json

SECTIONS = frozenset({'schema','requests','runtime','spans','logs','metrics','database_before',
                      'database_after','feature_flags','window','limitations'})


def encode(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'))


class ObservationPages:
    def __init__(self, observation):
        if set(observation) != SECTIONS:
            raise ValueError('Unexpected observation sections')
        # Freeze caller-owned values; no filesystem or evaluator lookup capability.
        self._sections = {k:encode(v) for k,v in observation.items()}

    def catalog(self):
        return {k:{'serialized_chars':len(v),'sha256':hashlib.sha256(v.encode()).hexdigest()}
                for k,v in sorted(self._sections.items())}

    def page(self, section, offset=0, *, max_bytes=6000):
        if not isinstance(section,str) or section not in self._sections:
            raise ValueError('Unknown section')
        text=self._sections[section]
        if type(offset) is not int or not 0<=offset<=len(text):
            raise ValueError('Invalid offset')
        if type(max_bytes) is not int or not 512<=max_bytes<=6000:
            raise ValueError('Invalid byte limit')
        def result(end):
            return {'section':section,'offset':offset,'next_offset':end if end<len(text) else None,
                    'total_chars':len(text),'sha256':hashlib.sha256(text.encode()).hexdigest(),
                    'encoding':'concatenate fragments then parse JSON; fragment alone may be incomplete',
                    'fragment':text[offset:end]}
        low,high=offset,len(text)
        while low<high:
            mid=(low+high+1)//2
            if len(encode(result(mid)).encode())<=max_bytes:
                low=mid
            else:
                high=mid-1
        page=result(low)
        if len(encode(page).encode())>max_bytes or (low==offset and offset<len(text)):
            raise ValueError('Page metadata leaves no content capacity')
        return page
