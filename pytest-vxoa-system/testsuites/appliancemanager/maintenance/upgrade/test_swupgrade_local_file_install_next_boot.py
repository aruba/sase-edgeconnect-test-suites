import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_local_file_install_next_boot,
    pytest.mark.skip()
]
class TestSWUpgradeLocalFileInstallNextBoot(VxoaSWUpgradeTemp, unittest.TestCase):
    """
    Install image via local file and select 'Install and set next boot partition'
    author: wchen
    """
    def init(self):
        self.view = self.up.el['button def_local_file']
        self.upgrade_type = self.up.el['radiobutton install_next_boot']
        self.successful_msg = self.up.el['text install_nb_suceessful']
        
    def verify(self):
        self.step.genStep("Verify the next boot partition id is {}".format(self.orig_data['non_active'][0]))
        assert_equal(self.orig_data['non_active'][0], [x for x in self.cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0])
    
    def test_SWUpgradeLocalFileInstallNextBoot(self):
        self.vxoaSWUpgradeTemp()
