from slowapi import Limiter
from slowapi.util import get_remote_address

class RateLimit:
    def __init__(self):
        self.limiter = Limiter(
            key_func=get_remote_address,
            default_limits=["100/minute"]
            )

    
    def apply_rate_limit(
            self,
            limit:str = "100/minute"
        ):
        return self.limiter.limit(limit)
    