import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_rename_tc
]
class TestAppQosPolicyRenameTrafficClass(unittest.TestCase):
    """
    When user navigates to Shaper page using the Traffic Class link and renames the class, verify that correct name is also reflected in QoS policy page
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.shaper = Shaper()
        self.qos = QoS()

    def test_appQosPolicyRenameTrafficClass(self):
        self.step.genStep("Add an entry for QoS policy with the traffic class")
        self.qos.be.button(ui_name=self.qos.ens["button add_rule"]).click()
        tc_list = self.qos.be.select(section=self.qos.tb.select(column=self.qos.el['table hdr_tc'])['xpath']).options
        tc_item = tc_list[9]
        self.qos.tb.set(value={self.qos.el['table hdr_tc']:tc_item})
        self.qos.be.button(ui_name=self.qos.ens["button apply"]).click()
        self.qos.waitWaitingDialogInvisiable()
        assert_true(self.qos.be.text(ui_name=self.qos.ens["text apply_success_msg"]).is_displayed())
        self.step.genStep("Verify jump to shaper page")
        self.shaper.menu.select()
        self.shaper.waitWaitingDialogInvisiable()
        self.step.genStep("Rename traffic class")
        tc_new_name = genRandomChar('alphabet', 8)
        self.shaper.tb.set(row=10, value={self.shaper.el['table hdr_tn']:tc_new_name})
        time.sleep(1)
        expect_tc_name = "10 - " + tc_new_name
        self.shaper.be.button(ui_name=self.shaper.el['button apply']).click()
        self.shaper.waitWaitingDialogInvisiable()
        assert_true(self.shaper.be.text(ui_name=self.shaper.el["text apply_success"]).is_displayed())
        self.step.genStep("Open qos policy page")
        self.qos.menu.select()
        self.qos.waitWaitingDialogInvisiable()
        self.step.genStep("Verify Traffic Class name is changed")
        namelist = [x[0] for x in self.qos.tb.data(columns=[self.qos.el['table hdr_tc']])]
        assert_true(expect_tc_name in namelist)
        assert_false(tc_item in namelist)
        self.step.genStep("Verify jump to shaper page")
        self.shaper.menu.select()
        self.shaper.waitWaitingDialogInvisiable()
        self.step.genStep("Restore traffic class")
        self.shaper.tb.set(row=10, value={self.shaper.el['table hdr_tn']:'\ue007'})
        time.sleep(1)
        self.shaper.be.button(ui_name=self.shaper.el['button apply']).click()
        self.shaper.waitWaitingDialogInvisiable()
        assert_true(self.shaper.be.text(ui_name=self.shaper.el["text apply_success"]).is_displayed())
        self.step.genStep("Open qos policy page")
        self.qos.menu.select()
        self.qos.waitWaitingDialogInvisiable()
        self.step.genStep("Verify Traffic Class name is restored")
        namelist = [x[0] for x in self.qos.tb.data(columns=[self.qos.el['table hdr_tc']])]
        assert_true('10' in namelist)
        assert_false(expect_tc_name in namelist)
        self.step.genStep("Remove the entry")
        self.qos.tb.delete()
        self.qos.be.button(ui_name=self.qos.ens["button apply"]).click()
        self.qos.waitWaitingDialogInvisiable()
        assert_true(self.qos.be.text(ui_name=self.qos.ens["text apply_success_msg"]).is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
