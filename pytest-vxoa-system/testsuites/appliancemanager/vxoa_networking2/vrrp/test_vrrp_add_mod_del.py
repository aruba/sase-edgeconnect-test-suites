import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.vrrp,
    pytest.mark.test_vrrp_add_mod_del
]
class TestVRRPAddModifyDelete(unittest.TestCase):
    """
    sel-787:Verify User can add/modify/delete VRRP
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __verifyAddModDel(self, options):
        self.vrrp.tb.delete()
        self.step.genStep("Verify options in Interface column")
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_add']).click()
        inf_opt = self.vrrp.be.select(comment='Interface Options',section=self.vrrp.tb.select(column=self.vrrp.el['table interface'])['loc']).options
        assert_true(assertRecordsEqual(inf_opt, options))
        assert_true(self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).is_enabled())
        assert_true(self.vrrp.be.button(ui_name=self.vrrp.el['button def_cancel']).is_enabled())
        self.step.genStep("Click Cancel button and verify")
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_cancel']).click(1)
        self.vrrp.waitWaitingDialogInvisiable(120)
        assert_false(self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).is_enabled())
        assert_false(self.vrrp.be.button(ui_name=self.vrrp.el['button def_cancel']).is_enabled())
        self.step.genStep("Add a VRRP entry and verify")
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_add']).click()
        gid = str(random.randint(1,255))
        add_entry = [gid,options[0],None,random.choice(['Up','Down']),genIpAddr()[0],str(random.randint(1,255)),str(random.randint(1,254)),None,random.choice([True,False]),None,genRandomChar('alphabet',8)]
        self.vrrp.tb.set(value=add_entry)
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).click(1)
        self.vrrp.waitWaitingDialogInvisiable(120)
        assert_true(self.vrrp.be.text(ui_name=self.vrrp.el['text successful_msg']).is_displayed())
        assert_false(self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).is_enabled())
        assert_false(self.vrrp.be.button(ui_name=self.vrrp.el['button def_cancel']).is_enabled())
        rest_data = self.vrrp.parseRest(applianceGet(RestURL.VRRP))
        table_data = self.vrrp.tb.data(columns=[self.vrrp.el['table group_id'],self.vrrp.el['table interface'],self.vrrp.el['table admin'],
                                                self.vrrp.el['table virtual_ip'],self.vrrp.el['table ad_timer'],self.vrrp.el['table priority_conf'],
                                                self.vrrp.el['table preemption'],self.vrrp.el['table description']])
        assert_true(assertRecordsEqual(table_data, rest_data))
        add_entry = [x for x in add_entry if x is not None]
        assert_equal([add_entry], rest_data)
        self.step.genStep("Modify a VRRP entry and verify")
        gid = str(random.randint(1,255))
        modify_entry = [gid,options[0],None,random.choice(['Up','Down']),genIpAddr()[0],str(random.randint(1,255)),str(random.randint(1,254)),None,random.choice([True,False]),None,genRandomChar('alphabet',8)]
        self.vrrp.tb.set(row=1,value=modify_entry)
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).click(1)
        self.vrrp.waitWaitingDialogInvisiable(120)
        rest_data = self.vrrp.parseRest(applianceGet(RestURL.VRRP))
        table_data = self.vrrp.tb.data(columns=[self.vrrp.el['table group_id'],self.vrrp.el['table interface'],self.vrrp.el['table admin'],
                                                self.vrrp.el['table virtual_ip'],self.vrrp.el['table ad_timer'],self.vrrp.el['table priority_conf'],
                                                self.vrrp.el['table preemption'],self.vrrp.el['table description']])
        assert_true(assertRecordsEqual(table_data, rest_data))
        modify_entry = [x for x in modify_entry if x is not None]
        assert_equal([modify_entry], rest_data)
        self.step.genStep("Delete a VRRP entry and verify")
        self.vrrp.tb.delete()
        self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).click(1)
        self.vrrp.waitWaitingDialogInvisiable(120)
        rest_data = self.vrrp.parseRest(applianceGet(RestURL.VRRP))
        table_data = self.vrrp.tb.data()
        assert_false(table_data)
        assert_false(rest_data)
        
    def test_vrrp_add_mod_del(self):
        self.vrrp = VRRP()
        self.__verifyAddModDel(['lan0', 'wan0'])
        
    def tearDown(self):
        try:
            appliancePost(RestURL.VRRP, [])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
