import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81518_73764,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81518_73764(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-48985: Interoperability -- <redacted-ip>_73764 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0328') + '_73764')

    def test_InteropUpgradeToSpecificVersionFrom81518_73764(self):
        self.systemVxoaUpgradeInteropCliTemp()
