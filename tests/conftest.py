"""OS capability fixtures shared by the native installer tests."""

import errno
from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.fixture
def directory_symlink() -> Callable[[Path, Path], None]:
    """Skip only feature cases when this OS denies or cannot create symlinks."""

    def create(link: Path, target: Path) -> None:
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                pytest.skip("OS denied symlink creation (WinError 1314); enable Developer Mode")
            if error.errno in {errno.EPERM, errno.EACCES, errno.ENOSYS, errno.ENOTSUP}:
                pytest.skip(f"OS denied or does not support symlink creation (errno {error.errno})")
            raise

    return create
