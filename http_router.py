#!/usr/bin/env python3
"""http_router - HTTP request router with path params and middleware."""
import sys, re

class Router:
    def __init__(self):
        self.routes = []
        self.middleware = []
    def add(self, method, path, handler):
        pattern = re.sub(r":([a-zA-Z_]+)", r"(?P<\1>[^/]+)", path)
        self.routes.append((method.upper(), re.compile(f"^{pattern}$"), handler))
    def get(self, path, handler):
        self.add("GET", path, handler)
    def post(self, path, handler):
        self.add("POST", path, handler)
    def use(self, mw):
        self.middleware.append(mw)
    def match(self, method, path):
        for m, pattern, handler in self.routes:
            if m == method.upper():
                match = pattern.match(path)
                if match:
                    return handler, match.groupdict()
        return None, {}
    def dispatch(self, method, path, context=None):
        if context is None:
            context = {}
        for mw in self.middleware:
            result = mw(method, path, context)
            if result is not None:
                return result
        handler, params = self.match(method, path)
        if handler is None:
            return {"status": 404, "body": "Not Found"}
        context["params"] = params
        return handler(context)

def test():
    r = Router()
    r.get("/users", lambda ctx: {"status": 200, "body": "list users"})
    r.get("/users/:id", lambda ctx: {"status": 200, "body": f"user {ctx['params']['id']}"})
    r.post("/users", lambda ctx: {"status": 201, "body": "created"})
    h, p = r.match("GET", "/users")
    assert h is not None and p == {}
    h2, p2 = r.match("GET", "/users/42")
    assert p2 == {"id": "42"}
    res = r.dispatch("GET", "/users/42")
    assert res["body"] == "user 42"
    assert r.dispatch("GET", "/nope")["status"] == 404
    assert r.dispatch("POST", "/users")["status"] == 201
    # middleware
    log = []
    r.use(lambda m, p, c: (log.append(f"{m} {p}"), None)[1])
    r.dispatch("GET", "/users")
    assert log == ["GET /users"]
    print("OK: http_router")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test()
    else:
        print("Usage: http_router.py test")
