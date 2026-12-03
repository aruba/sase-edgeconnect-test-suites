import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81513_71343,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81513_71343(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44533: Interoperability -- <redacted-ip>_71343 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0323') + '_71343')

    def test_InteropUpgradeToSpecificVersionFrom81513_71343(self):
        self.systemVxoaUpgradeInteropCliTemp()
