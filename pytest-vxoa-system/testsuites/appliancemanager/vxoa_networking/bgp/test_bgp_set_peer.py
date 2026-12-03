import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_set_peer
]
class TestBgpSetPeer(unittest.TestCase):
    """
    VXOA-30521: Verify options "Keep Alive imer", "Hold Timer", "Local Preference", "MED" and "AS Prepend Count" can be changed and saved.
    VXOA-30544: Verify options "Learned from a local BGP branch peer", "Learned from a local BGP branch-transit peer" and "Learned from a local BGP PE router" of "Route Export Policies" can be changed and saved.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_BgpSetPeer(self):
        cbgp = ConfBgp()
        self.sps = ApMgmGlobals.getAppliance()
        self.spsessions = ApplianceSession(self.sps)
        deploy_cfg = applianceGet(RestURL.DEPLOYMENT)
        local_ip = deploy_cfg['modeIfs'][0]['applianceIPs'][0]['ip']
        self.remote_ip = remote_ip = deploy_cfg['modeIfs'][0]['applianceIPs'][0]['wanNexthop']
        asn100 = '100'
        asn101 = '101'
        
        self.step.genStep('Enable BGP function with Router ID "{0}" and asn "{1}" in test appliance".'.format(local_ip, asn100))
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_route'], axes='following', section=cbgp.el['switch def_enable']).set(local_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_system'], axes='following', section=cbgp.el['switch def_enable']).set(asn100)
        
        self.step.genStep('Add a bgp peer with Router ID "{0}" and asn "{1}".'.format(remote_ip, asn101))
        cbgp.be.button(ui_name=cbgp.el['button def_add']).click(3)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_ip'],section=cbgp.el['section p_add'],axes='following').set(remote_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_asn'],section=cbgp.el['section p_add'],axes='following').set(asn101)
        cbgp.be.button(ui_name=cbgp.el['button p_add'],section=cbgp.el['section p_add']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Change options "Keep Alive Timer", "Hold Timer", "Local Preference", "MED", "input Metric",'
                          ' "Next-Hop-self" and "AS Prepend Count" of the bgp peer.')
        cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        p_local = random.randint(0,4294967295)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_local'],section=cbgp.el['section update_nei'],axes='following').set(p_local)
        p_med = random.randint(0,4294967295)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_med'],section=cbgp.el['section update_nei'],axes='following').set(p_med)
        p_as = random.randint(0,10)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_as'],section=cbgp.el['section update_nei'],axes='following').set(p_as)
        n_times = random.randint(2,200)
        p_keep = 30*n_times
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_keep'],section=cbgp.el['section update_nei'],axes='following').set(p_keep)
        p_hold = 90*n_times
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_hold'],section=cbgp.el['section update_nei'],axes='following').set(p_hold)
        p_metric = random.randint(0,4294967295)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_input_metric'],section=cbgp.el['section update_nei'],axes='following').set(p_metric)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_next_hop_self'],section=cbgp.el['section update_nei'],axes='following').set(True)
        
        self.step.genStep('Disable options "Learned from a local BGP branch peer", "Learned from a local BGP branch-transit peer" and "Learned from a local BGP PE router" of "Route Export Policies" of the bgp peer.')
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_bgp'],section=cbgp.el['section update_nei'],axes='following').set(False)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_transit'],section=cbgp.el['section update_nei'],axes='following').set(False)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_pe'],section=cbgp.el['section update_nei'],axes='following').set(False)
        cbgp.be.button(ui_name=cbgp.el['button update']).click(1)
        
        self.step.genStep('Apply them and verify they are applied successfully.')
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        assert_true(cbgp.be.text(ui_name=cbgp.el['text suc_apply']).is_displayed())
        
        self.step.genStep('Verify this setting is changed through checking rest URL.')
        rest_data = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR)[remote_ip]
        assert_equal(rest_data['loc_pref'], p_local)
        assert_equal(rest_data['med'], p_med)
        assert_equal(rest_data['as_prepend'], p_as)
        assert_equal(rest_data['ka'], p_keep)
        assert_equal(rest_data['hold'], p_hold)
        assert_equal(rest_data['export_map'], 483)
        assert_equal(rest_data['in_med'], p_metric)
        assert_equal(rest_data['next_hop_self'], True)
        
        self.step.genStep('Verify this setting is changed through checking web UI.')
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click()
        cbgp.waitWaitingDialogInvisiable(30)
        assert_equal([remote_ip, str(p_local), str(p_med), str(p_metric), str(p_as), str(p_keep), str(p_hold)], cbgp.tb.data(columns=[cbgp.el['table peer'], cbgp.el['table local_pe'], cbgp.el['table med'], cbgp.el['table metric'], cbgp.el['table as_pre'], cbgp.el['table keep'], cbgp.el['table hold']])[0])
        cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        assert_equal(False, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_bgp'],section=cbgp.el['section update_nei'],axes='following').value)
        assert_equal(False, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_transit'],section=cbgp.el['section update_nei'],axes='following').value)
        assert_equal(False, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_pe'],section=cbgp.el['section update_nei'],axes='following').value)
        
        self.step.genStep('Enable options "Learned from a local BGP branch peer", "Learned from a local BGP branch-transit peer" and "Learned from a local BGP PE router" of "Route Export Policies" of the bgp peer.')
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_bgp'],section=cbgp.el['section update_nei'],axes='following').set(True)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_transit'],section=cbgp.el['section update_nei'],axes='following').set(True)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_pe'],section=cbgp.el['section update_nei'],axes='following').set(True)

        self.step.genStep('Set next hop self as False.')
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_next_hop_self'],section=cbgp.el['section update_nei'],axes='following').set(False)
        cbgp.be.button(ui_name=cbgp.el['button update']).click(1)

        self.step.genStep('Apply them and verify they are applied successfully.')
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        assert_true(cbgp.be.text(ui_name=cbgp.el['text suc_apply']).is_displayed())

        self.step.genStep('Verify this setting is changed through checking rest URL.')
        rest_data = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR)[remote_ip]
        assert_equal(rest_data['export_map'], 4294967295)
        assert_equal(rest_data['next_hop_self'], False)
        
        self.step.genStep('Verify this setting is changed through checking web UI.')
        cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        assert_equal(True, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_bgp'],section=cbgp.el['section update_nei'],axes='following').value)
        assert_equal(True, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_transit'],section=cbgp.el['section update_nei'],axes='following').value)
        assert_equal(True, cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_learn_pe'],section=cbgp.el['section update_nei'],axes='following').value)
        cbgp.be.button(ui_name=cbgp.el['button close'], section=cbgp.el['section update_nei']).click(1)
        
    def tearDown(self):
        try:
            self.spsessions.execute("no bgp neighbor %s" % self.remote_ip)
            self.spsessions.execute("bgp disable")
            self.spsessions.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
