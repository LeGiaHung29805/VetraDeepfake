from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.security import APIKeyCookie

from ..access import auth
from . import cases


def mount(api, db, test, prefix):
    cookie = APIKeyCookie(name=auth.COOKIE["STAFF"], scheme_name="staffSession", auto_error=False)
    router = APIRouter(prefix=prefix, tags=["Investigation"], dependencies=[Depends(cookie)])

    def read(request, projection, arg):
        with db.begin() as c:
            actor, _ = auth.authenticate(c, request, "STAFF", test)
            return projection(c, actor, arg)

    @router.get("/users", response_model=cases.Results[cases.Subject])
    def users(request: Request, filters: Annotated[cases.Search, Query()]):
        return read(request, cases.users, filters)

    @router.get("/cases", response_model=cases.Results[cases.CaseRow])
    def index(request: Request, filters: Annotated[cases.CaseFilters, Query()]):
        return read(request, cases.cases, filters)

    @router.get("/cases/{id}", response_model=cases.CaseDetail)
    def detail(request: Request, id: UUID):
        return read(request, cases.detail, id)

    @router.get("/cases/{id}/summary", response_model=cases.Summary)
    def summary(request: Request, response: Response, id: UUID):
        data = read(request, cases.summary, id)
        response.headers["Content-Disposition"] = f'attachment; filename="vetra-{id}.json"'
        return data

    api.include_router(router)
