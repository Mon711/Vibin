from flask import session,redirect

from functools import wraps

def auth_reqd(func):
    # Decorate routes to require authentication
    @wraps(func)

    def decorated_func(*args,**kwargs):
        if session.get("access_token") is None:
            return redirect("/authenticate")
        return func(*args, **kwargs)
    return decorated_func    

