import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_show_dynamic_nat
]
class TestNATPolicyShowDynNat(unittest.TestCase):
    """
    Verify the dynamic nat can be show correctly.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_natpolicy_show_dynamic_nat(self):
        self.step.genStep('Enable Saas optimization for application "Adobe".')
        self.saas = SaasOpt()
        saas_sw = self.saas.be.checkbox(ui_name=self.saas.el['checkbox def_enable_saas_opt'])
        if saas_sw.value == True:
            saas_sw.set(False)
            btn_apply = self.saas.be.button(ui_name=self.saas.el['button def_apply'])
            btn_apply.click()
            self.saas.waitWaitingDialogInvisiable()
        else:
            btn_apply = self.saas.be.button(ui_name=self.saas.el['button def_apply'])
        time.sleep(50)
        saas_sw.set(True)
        btn_apply.click()
        self.saas.waitWaitingDialogInvisiable()
        time.sleep(20)
        Sel().refresh()
        time.sleep(20)
        self.saas.be.inputbox(ui_name=self.saas.be.el['vxoa_conf_policy']['inputbox def_search']).set('Adobe')
        self.saas.tb.set(row='Adobe', value={self.saas.el['table hdr_advertise']:True})
        btn_apply = self.saas.be.button(ui_name=self.saas.el['button def_apply'])
        btn_apply.click()
        self.saas.waitWaitingDialogInvisiable()
        
        self.step.genStep('Get the subnet data of monitor table.')
        time.sleep(50)
        mon_saas = MonSaasopt()
        subnets = self.saas.tb.data(self.saas.be.el['vxoa_monitor_saasoptimization']['table subnet'])
        assert_true(subnets != [])
        
        self.step.genStep('Switch NAT page and click advanced icon.')
        nat = Nat()
        natel = dict(list(nat.el.items())+list(nat.ens.items()))
        apply_sec = nat.be.icon(attr=natel['icon ctn_apply']).xpath
        ctn_sec = nat.be.icon(attr=natel['icon ctn_sec']).xpath
        map_btns_sec = nat.be.icon(attr=natel['icon map_btns']).xpath
        nat.be.icon(attr=natel['icon adv_btn'], section=ctn_sec).click()
        org_data = nat.tb.data([natel['table priority'], natel['table cmn_match_criteria']])
        time_sec = 0
        while time_sec < 300:
            self.step.genStep('Set check box "%s" as true.' % natel['checkbox show_dyn_nat'])
            cbx_sdp = nat.be.checkbox(ui_name=natel['checkbox show_dyn_nat'], section=nat.be.icon(attr=natel['icon map_btns']).xpath, ui_name_partial=True, axes='preceding-sibling')
            cbx_sdp.set(True)
            self.step.genStep('Get the table data for fields priority and dest ip.')
            real_data = nat.tb.data([natel['table priority'], natel['table cmn_match_criteria']])
            if not len(real_data) > len(org_data):
                time.sleep(30)
                time_sec += 30
                Sel().refresh()
                time.sleep(30)
                nat.be.icon(attr=natel['icon adv_btn'], section=ctn_sec).click()
            else:
                time_sec += 300
        
        self.step.genStep('Verify dynamic nat policies are showed for adobe.')
        real_nets = [y[1] for y in real_data]
        mc_str = 'Address Map adobe,  Protocol ip'
        assert_true(mc_str in real_nets)
        self.step.genStep('Verify priority of the policies are between 40000 and 50000.')
        for rd in real_data:
            if 'adobe' in rd[1]:
                assert_true(40000 <= int(rd[0]) <= 50000)
                
        self.step.genStep('Set check box "%s" as true and verify all the dynamic policies are concealed.' % natel['checkbox show_dyn_nat'])
        cbx_sdp.set(False)
        cur_data = nat.tb.data()
        assert_equal(1, len(real_data)-len(cur_data))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore Saas configuration.')
            self.saas.menu.select()
            time.sleep(10)
            self.saas.be.checkbox(ui_name=self.saas.el['checkbox def_enable_saas_opt']).set(False)
            self.saas.be.button(ui_name=self.saas.el['button def_apply']).click()
            self.saas.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT policy.')
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            disableNATPolicy(spsession, '10')
            spsession.close()
            Sel().quit()
        
        

        
