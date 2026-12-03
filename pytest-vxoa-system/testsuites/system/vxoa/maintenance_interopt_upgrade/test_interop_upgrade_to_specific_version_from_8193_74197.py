import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8193_74197
]
class TestInteropUpgradeToSpecificVersionFrom8193_74197(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-47685: Interoperability -- <redacted-ip>_74197 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0358') + '_74197')

    def test_InteropUpgradeToSpecificVersionFrom8193_74197(self):
        self.systemVxoaUpgradeInteropCliTemp()