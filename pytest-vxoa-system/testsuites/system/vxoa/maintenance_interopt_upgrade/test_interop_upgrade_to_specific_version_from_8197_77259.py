import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8197_77259
]
class TestInteropUpgradeToSpecificVersionFrom8197_77259(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52427: Interoperability -- <redacted-ip>_77259 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0362') + '_77259')

    def test_InteropUpgradeToSpecificVersionFrom8197_77259(self):
        self.systemVxoaUpgradeInteropCliTemp()
