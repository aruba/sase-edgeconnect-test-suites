import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8174_69966
]
class TestInteropUpgradeToSpecificVersionFrom8174_69966(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-43564: Interoperability -- <redacted-ip>_69966 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0334') + '_69966')

    def test_InteropUpgradeToSpecificVersionFrom8174_69966(self):
        self.systemVxoaUpgradeInteropCliTemp()
