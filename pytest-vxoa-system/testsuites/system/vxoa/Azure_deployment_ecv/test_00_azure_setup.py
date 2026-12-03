import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_dep_ecv,
    pytest.mark.test_00_azure_setup
]
class TestAzuredepecv1(AzuredepecvTemp, TestCase):
    """
    Azure ECV deployment setup testcase.
    author: srath
    """

    def test_00_azure_setup(self):
        self.download_vm_image()