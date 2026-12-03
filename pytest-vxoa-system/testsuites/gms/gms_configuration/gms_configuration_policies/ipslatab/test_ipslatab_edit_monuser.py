import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatab_edit_monuser
]
class TestIpslatabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit column is not displayed in IPSLA tab
    author: zzhou
    """

    def init(self):
        self.report = IpslaTab()

    def test_ipslatabEditMonuser(self):
        self.reportEditMonUserTemp()
