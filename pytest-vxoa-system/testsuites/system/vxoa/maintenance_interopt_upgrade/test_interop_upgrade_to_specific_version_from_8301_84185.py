import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8301_84185
]
class TestInteropUpgradeToSpecificVersionFrom8301_84185(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52430: Interoperability -- <redacted-ip>_84185 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0370') + '_84185')

    def test_InteropUpgradeToSpecificVersionFrom8301_84185(self):
        self.systemVxoaUpgradeInteropCliTemp()
