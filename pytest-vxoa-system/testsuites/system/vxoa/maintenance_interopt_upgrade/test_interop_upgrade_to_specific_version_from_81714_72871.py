import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81714_72871
]
class TestInteropUpgradeToSpecificVersionFrom81714_72871(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46284: Interoperability -- <redacted-ip>_72871 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0344') + '_72871')

    def test_InteropUpgradeToSpecificVersionFrom81714_72871(self):
        self.systemVxoaUpgradeInteropCliTemp()
