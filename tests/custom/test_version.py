from importlib import metadata

import whop_sdk
from whop_sdk import __version__


def test_the_package_exports_the_installed_version():
    assert __version__ == whop_sdk.__version__ == metadata.version("whop-sdk")
    assert "__version__" in whop_sdk.__all__
