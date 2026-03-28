#!/usr/bin/env python3
"""HTTP router with path params, middleware, groups — zero-dep."""
import re

class Router:
    def __init__(self):
        self.routes=[]; self.middleware=[]; self.groups=[]
    def add(self, method, path, handler):
        pattern=re.sub(r":(\w+)",r"(?P<\1>[^/]+)",path)
        self.routes.append({"method":method,"pattern":f"^{pattern}$","handler":handler,"path":path})
    def get(self, path, handler): self.add("GET",path,handler)
    def post(self, path, handler): self.add("POST",path,handler)
    def put(self, path, handler): self.add("PUT",path,handler)
    def delete(self, path, handler): self.add("DELETE",path,handler)
    def use(self, mw): self.middleware.append(mw)
    def group(self, prefix):
        g=Router(); g._prefix=prefix; self.groups.append(g); return g
    def match(self, method, path):
        for g in self.groups:
            if path.startswith(g._prefix):
                result=g.match(method,path[len(g._prefix):] or "/")
                if result: return result
        for route in self.routes:
            if route["method"]==method:
                m=re.match(route["pattern"],path)
                if m: return {"handler":route["handler"],"params":m.groupdict(),"path":route["path"]}
        return None
    def dispatch(self, method, path):
        result=self.match(method,path)
        if not result: return {"status":404,"body":"Not Found"}
        ctx={"method":method,"path":path,"params":result["params"]}
        for mw in self.middleware: ctx=mw(ctx)
        return result["handler"](ctx)

if __name__=="__main__":
    r=Router()
    r.use(lambda ctx:{**ctx,"user":"authenticated"})
    r.get("/",lambda ctx:{"status":200,"body":"Home"})
    r.get("/users/:id",lambda ctx:{"status":200,"body":f"User {ctx['params']['id']}"})
    r.post("/users",lambda ctx:{"status":201,"body":"Created"})
    api=r.group("/api")
    api.get("/health",lambda ctx:{"status":200,"body":"OK"})
    api.get("/items/:id",lambda ctx:{"status":200,"body":f"Item {ctx['params']['id']}"})
    tests=[("GET","/"),("GET","/users/42"),("POST","/users"),("GET","/api/health"),
           ("GET","/api/items/7"),("GET","/missing")]
    for method,path in tests:
        result=r.dispatch(method,path)
        print(f"  {method} {path} -> {result}")
