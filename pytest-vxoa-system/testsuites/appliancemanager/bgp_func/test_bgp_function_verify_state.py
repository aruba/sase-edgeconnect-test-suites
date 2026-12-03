import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_verify_state
]
class TestBgpFunctionVerifyState(unittest.TestCase):
    """
    VXOA-31946:Verify BGP state is correct while disable or enable BGP function.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_BgpFunctionVerifyState(self):
        cbgp = ConfBgp()
        spa_name = ['awa-vx1000a']
        self.sps = []
        for name in spa_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
        matched_ip = re.match('.*system mode bridge ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[0]['init_script'], re.S)
        local_ip = matched_ip.group(2)
        self.remote_ip = remote_ip = matched_ip.group(3)
        asn100 = '100'
        asn101 = '101'
        self.step.genStep('Enable BGP function with Router ID "{0}" and asn "{1}" in appliance "{2}".'.format(local_ip, asn100, spa_name[0]))
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_route'], axes='following', section=cbgp.el['switch def_enable']).set(local_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_system'], axes='following', section=cbgp.el['switch def_enable']).set(asn100)
        
        self.step.genStep('Add a bgp peer of vr2 with Router ID "{0}" and asn "{1}".'.format(remote_ip, asn101))
        cbgp.be.button(ui_name=cbgp.el['button def_add']).click(3)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_ip'],section=cbgp.el['section p_add'],axes='following').set(remote_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_asn'],section=cbgp.el['section p_add'],axes='following').set(asn101)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_enable_pass'],section=cbgp.el['section p_add'],axes='following').set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_con_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.button(ui_name=cbgp.el['button p_add'],section=cbgp.el['section p_add']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Wait some time and verify state for this bgp peer is "Established".')
        time.sleep(60)
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click()
        cbgp.waitWaitingDialogInvisiable(30)
        bgp_state = cbgp.tb.data()[0][3]
        assert_equal(bgp_state, 'Established')
        
        #self.step.genStep('Verify BGP state is "Active".')
        #assert_equal('Active', cbgp.be.icon(attr=cbgp.el['icon bgp_state']).text)
        
        self.step.genStep('Disable BGP and wait 20 seconds.')
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(False)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        #self.step.genStep('Verify BGP state is "Not Enabled"')
        #assert_equal('Not Enabled', cbgp.be.icon(attr=cbgp.el['icon bgp_state']).text)
        
    def tearDown(self):
        try:
            self.step.genStep('Disable BGP in appliance.')
            sess = self.spsessions[0]
            sess.execute("no bgp neighbor %s" % self.remote_ip)
            sess.execute("bgp disable")
            sess.close()
            self.step.genStep('Close VRs.')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
