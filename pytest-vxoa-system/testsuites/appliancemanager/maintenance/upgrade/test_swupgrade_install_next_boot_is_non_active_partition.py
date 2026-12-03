import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_install_next_boot_is_non_active_partition
]
class TestSWUpgradeInstallNextBootIsNonActivePartition(VxoaSWUpgradeTemp, unittest.TestCase):
    """
    Verify that 'Install and set next boot partition' option is always set the non-active partition as 'Next Boot' partition
    author: wchen
    """
    def init(self):
        self.view = self.up.el['button def_url']
        self.upgrade_type = self.up.el['radiobutton install_next_boot']
        self.successful_msg = self.up.el['text install_nb_suceessful']
    
    def switch_partition(self):
        self.exp_nbp = self.orig_data['non_active'][0]
        if self.exp_nbp != self.orig_data['next_boot_id']:
            self.step.genStep("Click '%s' button to Switch partition." % self.up.el['button def_switch_partition'])
            self.up.be.button(ui_name=self.up.el['button def_switch_partition']).click(1)
            self.up.waitWaitingDialogInvisiable(10)
            self.up.be.text(ui_name=self.up.be.el['common_element']['text successful_msg']).is_displayed()
            time.sleep(2)
            
            self.step.genStep("Verify the partition is switched.")
            cur_tb = self.up.tb.data()
            cur_nbp = [x for x in cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0]
            self.step.genInfo("Current next boot partition id: {}, expected next boot partition id: {}.".format(cur_nbp, self.exp_nbp))
            assert_equal(cur_nbp, self.exp_nbp)
    
    def verify(self):
        self.step.genStep("Verify the next boot partition id is {}".format(self.exp_nbp))
        assert_equal(self.exp_nbp, [x for x in self.cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0])
    
    def test_SWUpgradeInstallNextBootIsNonactive(self):
        self.vxoaSWUpgradeTemp()
