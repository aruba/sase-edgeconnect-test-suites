import pytest
from api.common.apmgm_dependency import *
from api.common.appliancerestsession import RestURL, applianceGet

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_config_nat
]
class TestNATPolicyConfigNat(unittest.TestCase):
    """
    sel-770 : Verify configuration about NAT can be set correctly.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_natpolicy_config_nat(self):
        self.step.genStep('Backup original configuration and generate test data for NAT.')
        self.nat = nat = Nat()
        natel = dict(list(nat.ens.items())+list(nat.el.items()))
        self.cbx_nai = cbx_nai = nat.be.checkbox(ui_name=natel['checkbox nat_inbound'], axes='following-sibling')
        self.cbx_nao = cbx_nao = nat.be.checkbox(ui_name=natel['checkbox nat_outbound'], axes='following-sibling')
        self.slt_ni = slt_ni = nat.be.select(ui_name=natel['select nat_ip'])
        self.slt_no = slt_no = nat.be.select(ui_name=natel['select nat_ip'], num=2)
        self.cbx_fbi = cbx_fbi = nat.be.checkbox(ui_name=natel['checkbox fallback'], num=2)
        self.cbx_fbo = cbx_fbo = nat.be.checkbox(ui_name=natel['checkbox fallback'], num=4)
        self.org_value = org_value = [cbx_nai.value, slt_ni.value, cbx_fbi.value, cbx_nao.value, slt_no.value, cbx_fbo.value]
        new_value = [not org_value[0], random.choice(slt_ni.options), not org_value[2], not org_value[3], random.choice(slt_no.options), not org_value[5]]
        
        self.step.genStep('Configure "NAT All Inbound", "NAT All Outbound" and its "NAT IP", "Fallback" randomly.')
        for elt, vlu in zip([cbx_nai, slt_ni, cbx_fbi, cbx_nao, slt_no, cbx_fbo], new_value):
            elt.set(vlu)
        
        self.step.genStep('Apply it.')
        nat.applyAndVerifyMsg()
        
        self.step.genStep('Verify new configuration is updated in web UI.')
        assert_equal(new_value, [cbx_nai.value, slt_ni.value, cbx_fbi.value, cbx_nao.value, slt_no.value, cbx_fbo.value])
        
        self.step.genStep('Verify new configuration is saved through checking rest URL.')
        nat_cfg = applianceGet(RestURL.NAT_ALL)
        assert_equal(new_value, [nat_cfg['inbound']['enable'], nat_cfg['inbound']['ipaddr'], nat_cfg['inbound']['fallback'], 
                                nat_cfg['outbound']['enable'], nat_cfg['outbound']['ipaddr'], nat_cfg['outbound']['fallback']])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore NAT configuration.')
            for elt, vlu in zip([self.cbx_nai, self.slt_ni, self.cbx_fbi, self.cbx_nao, self.slt_no, self.cbx_fbo], self.org_value):
                elt.set(vlu)
            self.nat.applyAndVerifyMsg()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT policy.')
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            disableNATPolicy(spsession, '10')
            spsession.close()
            Sel().quit()
        
        

        
