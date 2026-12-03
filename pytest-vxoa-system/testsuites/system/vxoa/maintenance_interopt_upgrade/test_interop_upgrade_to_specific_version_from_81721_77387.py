import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81721_77387
]
class TestInteropUpgradeToSpecificVersionFrom81721_77387(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52431: Interoperability -- <redacted-ip>_77387 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0351') + '_77387')

    def test_InteropUpgradeToSpecificVersionFrom81721_77387(self):
        self.systemVxoaUpgradeInteropCliTemp()
