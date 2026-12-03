import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8191_73334
]
class TestInteropUpgradeToSpecificVersionFrom8191_73334(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46981: Interoperability -- <redacted-ip>_73334 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0356') + '_73334')

    def test_InteropUpgradeToSpecificVersionFrom8191_73334(self):
        self.systemVxoaUpgradeInteropCliTemp()
