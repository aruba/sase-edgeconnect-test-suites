import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8178_70865
]
class TestInteropUpgradeToSpecificVersionFrom8178_70865(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44256: Interoperability -- <redacted-ip>_70865 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0338') + '_70865')

    def test_InteropUpgradeToSpecificVersionFrom8178_70865(self):
        self.systemVxoaUpgradeInteropCliTemp()
