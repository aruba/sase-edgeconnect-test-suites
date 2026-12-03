import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_monitoruser,
    pytest.mark.monitoruser
]
class TestNATPolicyMonitorUser(unittest.TestCase):
    """
    sel-773:Verify any setting can not be applied in monitor user.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_natpolicy_monitoruser(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        nat = Nat()
        natel = dict(list(nat.ens.items())+list(nat.el.items()))
        time.sleep(30)
        apply_sec = nat.be.icon(attr=natel['icon ctn_apply']).xpath
        ctn_sec = nat.be.icon(attr=natel['icon ctn_sec']).xpath
        map_btns_sec = nat.be.icon(attr=natel['icon map_btns']).xpath
        nat.be.icon(attr=natel['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Generate test data for NAT.')
        cbx_nai = nat.be.checkbox(ui_name=natel['checkbox nat_inbound'], axes='following-sibling')
        cbx_nao = nat.be.checkbox(ui_name=natel['checkbox nat_outbound'], axes='following-sibling')
        slt_ni = nat.be.select(ui_name=natel['select nat_ip'])
        slt_no = nat.be.select(ui_name=natel['select nat_ip'], num=2)
        cbx_fbi = nat.be.checkbox(ui_name=natel['checkbox fallback'], num=2)
        cbx_fbo = nat.be.checkbox(ui_name=natel['checkbox fallback'], num=4)
        cbx_act = nat.be.checkbox(ui_name=natel['checkbox active_map'], section=map_btns_sec, axes='preceding-sibling')
        opts = slt_ni.options
        opts.remove(slt_ni.value)
        ni_val = opts[0]
        opts = slt_no.options
        opts.remove(slt_no.value)
        no_val = opts[0]
        new_value = [not cbx_nai.value, ni_val, not cbx_fbi.value, not cbx_nao.value, no_val, not cbx_fbo.value, not cbx_act.value]
        
        self.step.genStep('Change any one settgings of "NAT All Inbound", "NAT All Outbound", "NAT IP", "Fallback", Active map and "Show Dynamic Policies".')
        btn_apply = nat.be.button(ui_name=natel['button def_apply'], section=apply_sec)
        btn_cancel = nat.be.button(ui_name=natel['button def_cancel'], section=apply_sec)
        for elt, vlu in zip([cbx_nai, slt_ni, cbx_fbi, cbx_nao, slt_no, cbx_fbo, cbx_act], new_value):
            self.step.genStep('Change any element in web page.')
            elt.set(vlu)
            self.step.genStep('Apply it.')
            btn_apply.click()
            nat.waitWaitingDialogInvisiable()
            self.step.genStep('Verify error message is showed.')
            assert_true(nat.be.text(ui_name=nat.be.el['common_element']['text no_permission']).is_displayed())
            btn_cancel.click()
        
        self.step.genStep('Add one map and apply.')
        nat.be.button(ui_name=natel['button add_map'], section=map_btns_sec).click()
        create_sec = nat.be.icon(attr=natel['icon create_map_sec']).xpath
        name1 = genRandomChar('alphabet', 7)
        nat.be.inputbox(ui_name=natel['inputbox map_name'], section=create_sec).set(name1)
        nat.be.button(ui_name=natel['button add'], section=create_sec).click()
        btn_apply.click()
        nat.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify error message is showed.')
        assert_true(nat.be.text(ui_name=nat.be.el['common_element']['text no_permission']).is_displayed())
        btn_cancel.click()
        
        self.step.genStep('Add one rule and apply.')
        nat.be.button(ui_name=natel['button add_rule'], section=ctn_sec).click()
        btn_apply.click()
        nat.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify error message is showed.')
        assert_true(nat.be.text(ui_name=nat.be.el['common_element']['text no_permission']).is_displayed())
        btn_cancel.click()
        
    def tearDown(self):
        try:
            Sel().createScreenShotOnFailure(time.ctime() + self.id())
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        

        
