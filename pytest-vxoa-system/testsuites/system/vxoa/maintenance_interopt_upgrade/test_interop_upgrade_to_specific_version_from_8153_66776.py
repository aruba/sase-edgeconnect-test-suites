import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8153_66776,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8153_66776(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39722:Interoperability -- <redacted-ip>_66776 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0313') + '_66776')
    
    def test_InteropUpgradeToSpecificVersionFrom8153_66776(self):
        self.systemVxoaUpgradeInteropCliTemp()
