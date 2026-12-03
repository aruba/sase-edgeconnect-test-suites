import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8158_68641,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8158_68641(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41075:Interoperability -- <redacted-ip>_68641 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0318') + '_68641')
    
    def test_InteropUpgradeToSpecificVersionFrom8158_68641(self):
        self.systemVxoaUpgradeInteropCliTemp()