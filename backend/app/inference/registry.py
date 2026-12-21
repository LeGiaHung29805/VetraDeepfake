"""Private research registry. No public promotion endpoint or inference execution."""

import json

from ..storage.db import execute, one
from ..storage.transactions import Problem, lock
from .bundle import validate


def install(c, config, manifest_path):
    bundle = validate(manifest_path, config)
    value = bundle.manifest
    identity = value.identity
    components = json.dumps(
        {"manifest_ref": bundle.manifest_ref, "manifest": json.loads(bundle.document_json)}
    )
    execute(
        c,
        """INSERT INTO model_bundles(bundle_id,manifest_hash,pipeline_id,model_version,transform_version,
        calibration_version,components,approval_ref,synthetic)
        VALUES(:id,:h,:p,:m,:t,:cal,CAST(:components AS jsonb),:approval,:syn) ON CONFLICT DO NOTHING""",
        id=identity.bundle_id,
        h=bundle.manifest_hash,
        p=identity.pipeline_id,
        m="|".join(b.model_version for b in value.branches),
        t="|".join(b.transform_version for b in value.branches),
        cal=value.fusion.calibration_version,
        components=components,
        approval=identity.approval_ref,
        syn=identity.synthetic,
    )
    row = one(
        c,
        "SELECT manifest_hash,components FROM model_bundles WHERE bundle_id=:id",
        id=identity.bundle_id,
    )
    if (
        not row
        or row.manifest_hash != bundle.manifest_hash
        or row.components != json.loads(components)
    ):
        raise Problem(409, "BUNDLE_IMMUTABLE")
    return identity.bundle_id


def resolve(c, config, bundle_id=None):
    if bundle_id is not None:
        row = one(c, "SELECT * FROM model_bundles WHERE bundle_id=:id", id=bundle_id)
    else:
        row = one(
            c,
            """SELECT b.* FROM model_bundles b JOIN model_pointers p USING(bundle_id)
            WHERE p.environment=:env""",
            env=config.environment,
        )
    if not row or row.synthetic != config.synthetic:
        raise Problem(503, "MISSING_BUNDLE")
    try:
        source = row.components["manifest_ref"]
        from .config import contained_file

        verified = validate(contained_file(config.bundle_root, source), config)
        expected = verified.manifest
        if (
            expected.identity.bundle_id != row.bundle_id
            or verified.manifest_hash != row.manifest_hash
            or json.loads(verified.document_json) != row.components["manifest"]
            or expected.identity.pipeline_id != row.pipeline_id
            or expected.identity.approval_ref != row.approval_ref
            or expected.fusion.calibration_version != row.calibration_version
        ):
            raise Problem(503, "BUNDLE_HASH_MISMATCH")
        return verified
    except (KeyError, TypeError, ValueError):
        raise Problem(503, "BUNDLE_INVALID") from None


def activate(c, config, bundle_id, *, expected_version):
    resolve(c, config, bundle_id)
    lock(c, "inference-pointer:" + config.environment)
    old = one(c, "SELECT * FROM model_pointers WHERE environment=:env", env=config.environment)
    if old:
        if expected_version != old.version:
            raise Problem(409, "POINTER_CONFLICT")
        execute(
            c,
            "UPDATE model_pointers SET bundle_id=:b,version=version+1 WHERE environment=:env",
            b=bundle_id,
            env=config.environment,
        )
        return old.version + 1
    if expected_version is not None:
        raise Problem(409, "POINTER_CONFLICT")
    execute(c, "INSERT INTO model_pointers VALUES(:env,:b,0)", env=config.environment, b=bundle_id)
    return 0
