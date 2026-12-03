import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81516_72911,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81516_72911(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46978: Interoperability -- <redacted-ip>_72911 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0326') + '_72911')

    def test_InteropUpgradeToSpecificVersionFrom81516_72911(self):
        self.systemVxoaUpgradeInteropCliTemp()
