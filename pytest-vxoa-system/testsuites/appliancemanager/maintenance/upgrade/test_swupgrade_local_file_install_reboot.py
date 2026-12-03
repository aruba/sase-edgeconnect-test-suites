import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_local_file_install_reboot,
    pytest.mark.skip()
]
class TestSWUpgradeLocalFileInstallReboot(VxoaSWUpgradeTemp, unittest.TestCase):
    """
    Install image via local file and select 'Install and Reboot'
    author: wchen
    """
    def init(self):
        self.view = self.up.el['button def_local_file']
        self.upgrade_type = self.up.el['radiobutton install_reboot']
    
    def test_SWUpgradeLocalFileInstallReboot(self):
        self.vxoaSWUpgradeTemp()
