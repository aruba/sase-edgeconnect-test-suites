import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_basic_function
]
class TestBgpFunctionBasicFunction(unittest.TestCase):
    """
    VXOA-30375:Verify basic function of BGP can works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_BgpFunctionBasicFunction(self):
        cbgp = ConfBgp()
        self.subnet_added = subnet_added = (lab_credentials.get('ip_3066') + '/24')
        self.step.genStep('Add a new subnet {} which will be advertised to BGP peer in test appliance.'.format(subnet_added))
        self.remote_subnet = [[subnet_added,50,'enable','enable','enable','disable','disable','Added by vxoa-30375']]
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
        time.sleep(30)
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click(15)
        assert_equal(int(self.drive_data['routes_num'][0]), len(cbgp.tb.data()))
        
        self.step.genStep('Verify subnet {} is learned by router VR2.'.format(subnet_added))
        self.vrs_name = ['awa-vr2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], 'BGP')
        assert_equal([subnet_added],vr_subnet['bgp'])
        
        self.step.genStep('Verify BGP state details are right.')
        cbgp.be.link(ui_name=cbgp.el['link config_bgp'],section=cbgp.el['link widget_config_subnet']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.icon(attr=cbgp.el['icon bgp_state_detail']).click(1)
        detail_text = cbgp.be.icon(attr=cbgp.el['icon view_bgp_detail']).text
        exp_text = 'BGP State Detail\nClose\nLocal router ID {0}\nLocal ASN {1}\nRejected due to bad scope subnets 0\n\
Rejected due to other preferred subnets 0\nRouterd last error time 0\nTunneld last error time 0\n\
Number of subnets advertised to BGP peers 1\nNumber of subnets learned from BGP peers {2}\nLast error from routerd\nLast error from tunneld bgp'.format(local_ip,asn100,int(self.drive_data['routes_num'][0])+1)
        assert_equal(exp_text, detail_text)
        cbgp.be.button(ui_name=cbgp.el['button p_close'],section=cbgp.el['text title_bsd']).click()
        
        #self.step.genStep('Verify BGP state is right.')
        #assert_equal('Active', cbgp.be.icon(attr=cbgp.el['icon bgp_state']).text)
        
        self.step.genStep('Verify table data of "BGP Peers" for this peer is right.')
        exp_dt = ['', remote_ip, asn101, 'Established', 'Soft Reset', 'Branch', self.drive_data['def_local_preference'][0], self.drive_data['def_med'][0], self.drive_data['def_input_metric'][0], self.drive_data['def_enable_imports'][0], '\u2022\u2022\u2022\u2022\u2022',
                    self.drive_data['def_as_prepend_count'][0], self.drive_data['def_next_hop_self'][0], self.drive_data['def_ka_timer'][0], self.drive_data['def_hold_timer'][0], remote_ip, '0', local_ip, '0', '1', '', '']
        assert_equal(exp_dt, cbgp.tb.data(columns=cbgp.el['table establish'], included=False)[0])
        
        self.step.genStep('Verify the "Details" in table of "BGP Peers" for this peer is right. ')
        cbgp.tb.select(row=1, column=cbgp.el['table details'], click=1)
        detail_text = cbgp.be.icon(attr=cbgp.el['icon table_detail']).text
        exp_text1 = 'BGP Neighbor Details\nClose\nPeer State Established\nPeer IP {0}\nLocal IP {1}\nRouter ID {0}\nLast Error 0\nLast Subnet Error Code 0\nRoutes Received {2}\nRoutes Sent 1\n'.format(remote_ip,local_ip,int(self.drive_data['routes_num'][0])+1)
        exp_text2 = '\nPeer Caps 1\nLast Updated Time 0\nUpdates Received 2\nUpdates Sent 1\nLast Received Error 0\nLast Received Error Subcode 0\nLast Received Error Time 0\nLast Sent Error 0\nLast Sent Error Subcode 0\nLast Sent Error Time 0\n'
        cbgp.be.button(ui_name=cbgp.el['button p_close'],section=cbgp.el['text title_bnd']).click()
        assert_true(exp_text1 in detail_text and exp_text2 in detail_text)
        
        self.step.genStep('Disable BGP function.')
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(False)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Verify "BGP State Details" is right.')
        cbgp.be.icon(attr=cbgp.el['icon bgp_state_detail']).click(1)
        detail_text = cbgp.be.icon(attr=cbgp.el['icon view_bgp_detail']).text
        exp_text = ('BGP State Detail\nClose\nLocal router ID 0.0.0.0\nLocal ASN 0\nRejected due to bad scope subnets 0\n\
Rejected due to other preferred subnets 0\nRouterd last error time 0\nTunneld last error time 0\n\
Number of subnets advertised to BGP peers 0\nNumber of subnets learned from BGP peers 0\nLast error from routerd\nLast error from tunneld bgp')
        assert_equal(exp_text, detail_text)
        cbgp.be.button(ui_name=cbgp.el['button p_close'],section=cbgp.el['text title_bsd']).click()
        
        #self.step.genStep('Verify "BGP State" is right.')
        #assert_equal('Not Enabled', cbgp.be.icon(attr=cbgp.el['icon bgp_state']).text)
        
        self.step.genStep('Verify table data of "BGP Peers" for this peer is right.')
        exp_dt = ['', remote_ip, asn101, '', '', '', 'Branch', self.drive_data['def_local_preference'][0], self.drive_data['def_med'][0], self.drive_data['def_input_metric'][0], self.drive_data['def_enable_imports'][0], '\u2022\u2022\u2022\u2022\u2022', self.drive_data['def_as_prepend_count'][0], self.drive_data['def_next_hop_self'][0], self.drive_data['def_ka_timer'][0], self.drive_data['def_hold_timer'][0], '', '', '', '', '', '', '']
        assert_equal(exp_dt, cbgp.tb.data()[0])
        
    def tearDown(self):
        try:
            self.step.genStep('Disable BGP in appliance.')
            sess = self.spsessions[0]
            sess.execute("no bgp neighbor %s" % self.remote_ip)
            sess.execute("bgp disable")
            sess.execute("no subnet %s" % self.subnet_added)
            sess.close()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
