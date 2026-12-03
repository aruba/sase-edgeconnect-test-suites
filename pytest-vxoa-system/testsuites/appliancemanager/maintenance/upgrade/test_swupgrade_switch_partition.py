import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_switch_partition
]
class TestSWUpgradeSwitchPartition(unittest.TestCase):
    """
    Verify the Switch Partition and Reboot function work properly
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_SWUpgradeSwitchPartition(self):
        self.up = Upgrade()
        self.tb_header = self.up.tb.header
        time.sleep(2)
        self.orig_data = {'tb_data': self.up.tb.data()}
        self.orig_data['active_id'] = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table active'])] == 'yes'][0][0]
        self.orig_data['non_active_ver'] = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table active'])] == 'no'][0][3]
        for p in [self.up.el['table active'],self.up.el['table next_boot']]:
            self.step.genStep("Verify there is only one '{}' partition in the '{}' table.".format(p,self.up.el['text def_installed_images']))
            matched_partition = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(p)] == 'yes']
            self.step.genInfo("'{}' partition: {}".format(p, matched_partition))
            assert_equal(len(matched_partition), 1)
        
        self.step.genStep("Verify the '{}' partition version is the same as the system brief info in the top right corner.".format(self.up.el['table active']))
        assert_true(self.up.be.text(ui_name=[x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table active'])] == 'yes'][0][-1], 
                                    section=self.up.be.icon(attr=self.up.be.el['vxoa_common_element']['icon site_header'],comment='site header').xpath).is_displayed())
        
        for i in range(3):
            cur_tb = self.up.tb.data()
            exp_nbp = '1' if [x for x in cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0] == '2' else '2'
            self.step.genStep("Click '%s' button to Switch partition." % self.up.el['button def_switch_partition'])
            self.up.be.button(ui_name=self.up.el['button def_switch_partition']).click(1)
            self.up.waitWaitingDialogInvisiable(10)
            self.up.be.text(ui_name=self.up.be.el['common_element']['text successful_msg']).is_displayed()
            time.sleep(2)
            
            self.step.genStep("Verify the partition is switched.")
            cur_tb = self.up.tb.data()
            cur_nbp = [x for x in cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0]
            self.step.genInfo("Current next boot partition id: {}, expected next boot partition id: {}.".format(cur_nbp, exp_nbp))
            assert_equal(cur_nbp, exp_nbp)
        
        self.step.genStep("Click '%s' button to reboot appliance." % self.up.el['button def_reboot'])
        self.up.be.button(ui_name=self.up.el['button def_reboot']).click(1)
        self.up.be.button(ui_name=self.up.el['button def_reboot'],section=self.up.el['section reboot']).click(180)
        
        self.step.genStep("Verify the current version is {}.".format(self.orig_data['non_active_ver']))
        assert_true(Login().login())
        assert_true(self.up.be.text(ui_name=self.orig_data['non_active_ver'], 
                                    section=self.up.be.icon(attr=self.up.be.el['vxoa_common_element']['icon site_header'],comment='site header').xpath).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals().getAppliance())
            spsession.execute("boot system {}".format(self.orig_data['active_id']))
            rebootApp(spsession)
            spsession.close()
            time.sleep(30)
            
