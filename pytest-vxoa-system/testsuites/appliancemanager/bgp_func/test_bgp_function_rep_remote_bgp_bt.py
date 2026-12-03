import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_rep_remote_bgp_bt
]
class TestBgpFunctionRepRemoteBgpBt(unittest.TestCase):
    """
    VXOA-30382: Verify Route Export Policies: Remote BGP branch-transit peer.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_BgpFunctionRepRemoteBgpBt(self):
        cbgp = ConfBgp()
        self.subnet_added = subnet_added = (lab_credentials.get('ip_3074') + '/24')
        sps_name = ['awa-vx1000a', 'awa-vx1000e']
        self.sps = []
        for name in sps_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.vrs_name = ['awa-vr2', 'awa-csr1000v']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        matched_ip = re.match('.*system mode bridge ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[0]['init_script'], re.S)
        local_ip = matched_ip.group(2)
        self.remote_ip = remote_ip = matched_ip.group(3)
        
        matched_ip = re.match('.*system mode router ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[1]['init_script'], re.S)
        local_ipe = matched_ip.group(2)
        self.remote_ipe = remote_ipe = matched_ip.group(3)
        self.remote_ips = [remote_ip, remote_ipe]
        
        self.step.genStep('Enable bgp in appliance "{}" and add bgp peer "{}" with type branch-transit.'.format(sps_name[1],self.vrs_name[1]))
        sess = self.spsessions[1]
        sess.execute("bgp asn 102")
        sess.execute("bgp router-id {}".format(local_ipe))
        sess.execute("bgp enable")
        sess.execute("bgp neighbor {} remote-as 102 branch-transit".format(remote_ipe))
        
        
        
        self.step.genStep('Enable option "Redistribute learned BGP routes to Ecorg peers" in appliance "{}".'.format(sps_name[1]))
        sess.execute("system auto-subnet bgp-redistribute enable")
        
        self.step.genStep('Create a correct tunnel to appliance "{0}" in appliance "{1}".'.format(sps_name[0], sps_name[1]))
        sess.execute("interface tunnel test_tunnel_1 create {0} {1} 32 auto udp".format(local_ipe, local_ip))
        sess.execute("interface tunnel test_tunnel_1 admin up")
        
        self.step.genStep('Create a correct tunnel to appliance "{0}" in appliance "{1}".'.format(sps_name[1], sps_name[0]))
        self.spsessions[0].execute("interface tunnel test_tunnel_0 create {1} {0} 32 auto udp".format(local_ipe, local_ip))
        self.spsessions[0].execute("interface tunnel test_tunnel_0 admin up")
        
        asn100 = '100'
        asn101 = '101'
        self.step.genStep('Enable BGP function with Router ID "{0}" and asn "{1}" in appliance "{2}".'.format(local_ip, asn100, sps_name[0]))
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_route'], axes='following', section=cbgp.el['switch def_enable']).set(local_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_system'], axes='following', section=cbgp.el['switch def_enable']).set(asn100)
        
        self.step.genStep('Add a bgp peer of vr2 with Router ID "{0}" and asn "{1}".'.format(remote_ip, asn101))
        cbgp.be.button(ui_name=cbgp.el['button def_add']).click(3)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_ip'],section=cbgp.el['section p_add'],axes='following').set(remote_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_asn'],section=cbgp.el['section p_add'],axes='following').set(asn101)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_remote_tran'],section=cbgp.el['section p_add'],axes='following').set(True)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_enable_pass'],section=cbgp.el['section p_add'],axes='following').set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_con_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.button(ui_name=cbgp.el['button p_add'],section=cbgp.el['section p_add']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Wait some time and verify state for this bgp peer is "Established".')
        time.sleep(70)
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click()
        cbgp.waitWaitingDialogInvisiable(30)
        bgp_state = cbgp.tb.data()[0][3]
        assert_equal(bgp_state, 'Established')
        
        self.step.genStep('Verify route {} is learned in appliance {}.'.format(subnet_added,sps_name[0]))
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.be.el['vxoa_conf_routes_tab']['button def_learned']).click()
        assert_true([subnet_added] in cbgp.tb.data(columns=[cbgp.be.el['vxoa_conf_routes_tab']['table subnet']]))
        
        self.step.genStep('Verify subnet {} is learned by router VR2.'.format(subnet_added))
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], 'BGP')
        assert_true(subnet_added in vr_subnet['bgp'])

        # Disable this verification for WAD.
        # self.step.genStep('Disable option "Route Export Policies: Remote BGP branch-transit peer".')
        # cbgp.be.link(ui_name=cbgp.el['link config_bgp'], section=cbgp.el['link widget_config_subnet']).click(1)
        # cbgp.waitWaitingDialogInvisiable(120)
        # cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        # cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_remote_tran'],section=cbgp.el['section update_nei'],axes='following').set(False)
        # cbgp.be.button(ui_name=cbgp.el['button update']).click(1)
        # cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        # cbgp.waitWaitingDialogInvisiable(10)
        #
        # self.step.genStep('Verify subnet {} is removed from router VR2.'.format(subnet_added))
        # time.sleep(10)
        # vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], 'BGP')
        # assert_false(subnet_added in vr_subnet['bgp'])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore appliances setting.')
            for num,sess in enumerate(self.spsessions):
                sess.execute("bgp disable")
                sess.execute("no bgp neighbor %s" % self.remote_ips[num])
                sess.execute("system auto-subnet bgp-redistribute disable")
                sess.execute("no interface tunnel test_tunnel_{}".format(num))
                sess.close()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
