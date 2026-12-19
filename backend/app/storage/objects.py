"""Private filesystem adapter for isolated retention/recovery drills.

Opaque UUID namespaces only; never mounted as static content or enabled for uploads.
"""

import shutil
from pathlib import Path
from uuid import UUID


class PrivateObjects:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        (self.root / ".deleted").mkdir(exist_ok=True, mode=0o700)
        self._markers()

    def _markers(self):
        folder = self.root / ".deleted"
        if folder.is_symlink() or folder.resolve().parent != self.root:
            raise OSError("OBJECT_BOUNDARY")
        return folder

    def case_path(self, request_id):
        path = self.root / str(UUID(str(request_id)))
        if path.is_symlink() or not path.resolve().is_relative_to(self.root):
            raise OSError("OBJECT_BOUNDARY")
        return path

    def put(self, request_id, object_id, data):
        path = self.case_path(request_id)
        if (self._markers() / path.name).exists():
            raise OSError("REQUEST_DELETED")
        path.mkdir(exist_ok=True, mode=0o700)
        target = path / str(UUID(str(object_id)))
        with target.open("xb") as output:
            output.write(data)
        return len(data)

    def delete_for_request(self, request_id, object_id):
        target = self.case_path(request_id) / str(UUID(str(object_id)))
        if target.is_symlink():
            raise OSError("OBJECT_BOUNDARY")
        target.unlink(missing_ok=True)

    def purge_request(self, request_id):
        target = self.case_path(request_id)
        marker = self._markers() / target.name
        if marker.is_symlink():
            raise OSError("OBJECT_BOUNDARY")
        if not marker.exists():
            marker.touch(mode=0o600, exist_ok=False)
        if target.exists():
            # Verify the resolved absolute recursive target before deletion on Windows.
            if target.resolve().parent != self.root or any(
                p.is_symlink() for p in target.rglob("*")
            ):
                raise OSError("OBJECT_BOUNDARY")
            shutil.rmtree(target)

    def remaining(self, request_id):
        target = self.case_path(request_id)
        return sum(1 for item in target.rglob("*") if item.is_file()) if target.exists() else 0

    def request_ids(self):
        result = []
        for path in self.root.iterdir():
            if path.name.startswith("."):
                continue
            try:
                value = UUID(path.name)
            except ValueError:
                raise OSError("OBJECT_BOUNDARY") from None
            self.case_path(value)
            if path.is_dir():
                result.append(value)
            else:
                raise OSError("OBJECT_BOUNDARY")
        return result

    def prune_markers(self, before):
        for marker in self._markers().iterdir():
            try:
                UUID(marker.name)
            except ValueError:
                raise OSError("OBJECT_BOUNDARY") from None
            if marker.is_symlink() or not marker.is_file():
                raise OSError("OBJECT_BOUNDARY")
            if marker.stat().st_mtime <= before.timestamp():
                marker.unlink()

    def deleted_request_ids(self):
        result = []
        for marker in self._markers().iterdir():
            if marker.is_symlink() or not marker.is_file():
                raise OSError("OBJECT_BOUNDARY")
            try:
                result.append(UUID(marker.name))
            except ValueError:
                raise OSError("OBJECT_BOUNDARY") from None
        return result
