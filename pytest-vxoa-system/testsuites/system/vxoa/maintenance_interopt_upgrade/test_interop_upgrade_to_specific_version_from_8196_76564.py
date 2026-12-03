import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8196_76564
]
class TestInteropUpgradeToSpecificVersionFrom8196_76564(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52426: Interoperability -- <redacted-ip>_76564 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0361') + '_76564')

    def test_InteropUpgradeToSpecificVersionFrom8196_76564(self):
        self.systemVxoaUpgradeInteropCliTemp()
