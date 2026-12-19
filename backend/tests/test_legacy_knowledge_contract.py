import hashlib

from backend.app.storage.db import execute

from .test_knowledge_workflow import W, setup_flow, write


def test_legacy_manual_proposal_and_list_routes(env):
    editor, reviewer, publisher, card, _ = setup_flow(env)
    # A distinct scanned-document fixture enables the older manual-draft API.
    content = b"legacy-contract-document"
    digest = hashlib.sha256(content).digest()
    original = card["draft"]
    with env.migrate.begin() as c:
        source = execute(
            c, "SELECT source_id FROM ku_documents WHERE document_id=:d", d=original["document_id"]
        ).scalar_one()
        document = execute(
            c,
            """INSERT INTO ku_documents(source_id,external_id,revision_hash,fingerprint,redacted_body,privacy_state)
            VALUES(:s,'legacy-contract',:h,:h,'Synthetic guidance','PENDING') RETURNING document_id""",
            s=source,
            h=digest,
        ).scalar_one()
    body = {**original, "document_id": str(document), "revision_hash": digest.hex()}
    created = write(editor, "/knowledge/proposals", body)
    assert created["state"] == "PENDING_PRIVACY"
    proposals = reviewer.get(W + "/knowledge/proposals")
    assert proposals.status_code == 200
    assert created["card_id"] in {item["card_id"] for item in proposals.json()}
    assert editor.get(W + "/knowledge/proposals").status_code == 403
    releases = publisher.get(W + "/knowledge/releases")
    assert releases.status_code == 200 and releases.json() == []
    assert reviewer.get(W + "/knowledge/releases").status_code == 403
