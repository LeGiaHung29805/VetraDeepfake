from fastapi import APIRouter

from ..access import auth
from ..access.http import token_type
from ..access.scope import staff
from ..http_contracts import include_web
from .readiness import InferenceReadiness, inspect


def mount(api, db, test, runtime, config=None):
    for prefix, realm in (("/api/v1/deepfake", "USER"), ("/api/v1/admin", "STAFF")):
        router = APIRouter(prefix=prefix, tags=["Inference readiness"])
        Token = token_type(db, test, realm)

        def handler_for(current_realm, token_annotation):
            def status(token: token_annotation):
                with db.begin() as c:
                    actor = auth.bearer(c, token, test, current_realm)
                    if current_realm == "STAFF":
                        staff(c, actor, "operator")
                    return inspect(
                        c,
                        mode=runtime.mode,
                        test=test,
                        config=config,
                        deep=current_realm == "STAFF",
                    )

            return status

        router.add_api_route(
            "/inference/readiness",
            handler_for(realm, Token),
            methods=["GET"],
            response_model=InferenceReadiness,
        )
        api.include_router(router)
        include_web(api, router)
