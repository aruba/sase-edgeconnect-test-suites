import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_soft_reset
]
class TestBgpFunctionSoftReset(unittest.TestCase):
    """
    VXOA-43386:Verify function "Soft Reset" can work well in BGP testing.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_bgp_function_soft_reset(self):
        cbgp = ConfBgp()
        self.subnet_added = subnet_added = (lab_credentials.get('ip_3066') + '/24')
        self.step.genStep('Add a new subnet {} which will be advertised to BGP peer in test appliance.'.format(subnet_added))
        self.remote_subnet = [[subnet_added,50,'enable','enable','enable','disable','disable','Added by vxoa-43386']]
        spa_name = ['awa-vx1000a']
        self.sps = []
        for name in spa_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.BGPCli.addSubnet(self.spsessions[0], self.remote_subnet)
        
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
        
        self.step.genStep('Verify some routes are learned from the bgp peer in this appliance.')
        time.sleep(80)
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click()
        assert_equal(int(self.drive_data['routes_num'][0]), len(cbgp.tb.data()))
        
        self.step.genStep('Verify subnet {} is learned by router VR2.'.format(subnet_added))
        self.vrs_name = ['awa-vr2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], 'BGP')
        assert_equal([subnet_added],vr_subnet['bgp'])
        
        self.step.genStep('Add a new route into test appliance.')
        self.subnet_added_2 = subnet_added_2 = (lab_credentials.get('ip_3073') + '/24')
        self.remote_subnet_2 = [[subnet_added_2,50,'enable','enable','enable','disable','disable','Added by vxoa-43386']]
        self.BGPCli.addSubnet(self.spsessions[0], self.remote_subnet_2)
        
        self.step.genStep('Add a new route into VR router.')
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_3074')), next_hop = (lab_credentials.get('ip_0542')))
        
        self.step.genStep('Click button "Soft Reset".')
        cbgp.be.link(ui_name=cbgp.el['link config_bgp'],section=cbgp.el['link widget_config_subnet']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.tb.select(1, cbgp.el['table soft_reset'], click=2)
        cbgp.be.button(ui_name=cbgp.el['button confirm_ok']).click(3)
        
        self.step.genStep('Verify the two routes are learned by each other.')
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click()
        assert_equal(int(self.drive_data['routes_num'][0])+1, len(cbgp.tb.data()))
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], 'BGP')
        assert_equal([subnet_added, subnet_added_2],vr_subnet['bgp'])
        
    def tearDown(self):
        try:
            self.step.genStep('Disable BGP in appliance.')
            sess = self.spsessions[0]
            sess.execute("no bgp neighbor %s" % self.remote_ip)
            sess.execute("bgp disable")
            sess.execute("no subnet %s" % self.subnet_added)
            sess.execute("no subnet %s" % self.subnet_added_2)
            sess.close()
            self.step.genStep('Close VRs.')
            configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_3074')), next_hop = (lab_credentials.get('ip_0542')), do_remove='del')
            clearAllVRInfo(self.vrs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
