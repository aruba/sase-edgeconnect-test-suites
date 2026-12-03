import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.cli.tunnelscli import *
from StcPython import StcPython
import os
import sys


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_spirent,
    pytest.mark.Test_BGP_With_Spirent_VXOA_48416
]
class Test_BGP_With_Spirent_VXOA_48416(TestCase):
    """
    VXOA-48416: Spirent BGP configuration - test case for scaling with 30K BGP learned routes.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR4', 'sqabgp3-VR9']
        self.vrs = createSpecificVRInfo(self.vr_names)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ecva_wan0 = self.tb_params['ecva-wan0-ip']
        self.ecva_lan0 = self.tb_params['ecva-lan0-ip']
        self.ecva_wan1 = self.tb_params['ecva-wan1-ip']
        self.ecva_lan1 = self.tb_params['ecva-lan1-ip']
        self.ecvc_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvc_lan0 = self.tb_params['ecvc-lan0-ip']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.vr9_g1 = self.tb_params['VR9-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.tun_cli = TunnelsCli()
        # Spirent iBGP on ecva lan0
        self.vrt_ip = (lab_credentials.get('ip_1244'))
        self.md5_pwd = genRandomChar('alphabet', 8)
        # BGP config
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.ecva_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr2_g2, 102, 'enable', 0, 'branch', 511, self.md5_pwd, 'enable', 100, 0, 30, 90, 11],
                    [self.vrt_ip, 105, 'enable', 0, 'branch', 511, '', 'enable', 100, 0, 30, 90, 22]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            },
            '1': {
                'config': ['enable', 300, self.ecvc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr9_g1, 309, 'enable', 0, 'branch', 511, self.md5_pwd, 'enable', 100, 0, 30, 90, 44]
                ],
                'subnet': [(lab_credentials.get('ip_0169') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 102,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 11,
                'neighbor': [
                    [self.ecva_wan1, 100, self.md5_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 11]
                ],
                'subnet': [(lab_credentials.get('ip_2377')), (lab_credentials.get('ip_1252'))]
            },
            '2': {
                'asn': 309,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 44,
                'neighbor': [
                    [self.ecvc_lan0, 300, self.md5_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 44]
                ],
                'subnet': [(lab_credentials.get('ip_2637')), (lab_credentials.get('ip_1264'))]
            }
        }
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.ecva_wan0,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 60, 8860],
                'adv_sp_to_ospf': ['enable', 2, 61, 8861],
                'adv_local_to_ospf': ['enable', 2, 62, 8862],
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        self.ospf_on_vr = {
            '1': {
                'process_id': 10,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 33, 8830]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1251')), (('255.255.255.0')), 10]
                ],
                'subnet': [(lab_credentials.get('ip_2484')), (lab_credentials.get('ip_1250'))]
            }
        }
        self.ospf_setup = 1
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c', self.ecva_wan0, self.ecvc_wan0, 0],
            ['c2a', self.ecvc_wan0, self.ecva_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # Expected BGP Peer state
        self.bgp_phase = 2
        self.expected_state = ['Established', 'Admin Down']
        # VXOA
        self.beyond_8194 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0359')))
        self.beyond_8173 = True if self.beyond_8194 else compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
        self.beyond_817 = True if self.beyond_8173 else compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.step.genInfo("beyond_817: %s, beyond_8194: %s" % (self.beyond_817, self.beyond_8194))
        # Spirent python STC
        self.stc = StcPython()
        # route high water mark alarm (28500), so advertised 30k routes will expected only 28500 routes
        self.spirent_adv_expected = 28500
        # VMware ESXi vim-cmd
        self.vm_host = self.drive_data['vm_host'][0]
        self.vm_user = self.drive_data['vm_user'][0]
        self.vm_pwd = self.drive_data['vm_pwd'][0]
        self.vm_name = self.drive_data['vm_name'][0]
        self.vm_id = int(self.drive_data['vm_id'][0])
        self.vm_na_key_lan0 = int(self.drive_data['vm_na_key_lan0'][0])
        self.vmware_sess = session.VMware_ESXi_Shell({
            'mgmt_addr': self.vm_host,
            'login': self.vm_user,
            'password': self.vm_pwd
        })
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def createTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
            for tn in self.tunnels:
                if tn[-1] == sp:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for sp, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[sp]
            self.step.genStep("Verify %s tunnels are created and up on %s." % (exp_count, self.sp_names[sp]))
            self.tun_cli.verifyTunnelsUpCount(sess, exp_count, loops=30, interval=10, passthroughinclude=False)

    def test_BGP_With_Spirent_VXOA_48416(self):
        ss_status = 'enable'
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (ss_status, self.sp_names[sp]))
            configSubnetsSharing(sess, ss_status)
            self.step.genStep("%s 'Automatically advertise local subnets' on %s" % (ss_status, self.sp_names[sp]))
            configLocalSubnetsSharing(sess, ss_status)
            self.step.genStep("%s 'Redistribute BGP routes to Ecorg peers' on %s" % (ss_status, self.sp_names[sp]))
            sess.execute('system auto-subnet bgp-redistribute %s' % ss_status)
            self.step.genStep("%s 'Redistribute OSPF routes to Ecorg peers' on %s" % (ss_status, self.sp_names[sp]))
            sess.execute('system auto-subnet ospf-redistribute %s' % ss_status)
            self.step.genStep("Use the system network-memory command to erase system network memory.")
            sess.execute("system network-memory erase")

        self.BGPCli.configSubnetSharedOutboundRouteMap821x(self.spsessions)

        for key in self.bgp_on_sp:
            sp = int(key)
            sn = self.bgp_on_sp[str(key)]['subnet']
            nh = self.bgp_on_sp[str(key)]['neighbor'][0][0]
            for subnet in sn:
                self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                self.spsessions[sp].execute('no subnet %s nexthop %s' % (subnet, nh))
                time.sleep(5)
                self.spsessions[sp].execute('subnet %s nexthop %s' % (subnet, nh))
                if not self.is_821x:
                    self.spsessions[sp].execute('subnet %s nexthop %s advertize enable' % (subnet, nh))
                    if not self.beyond_8173:
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize-routing enable' % (subnet, nh))
                    else:
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize-bgp enable' % (subnet, nh))
                    self.spsessions[sp].execute('subnet %s nexthop %s advertize-ospf enable' % (subnet, nh))
                    self.spsessions[sp].execute('subnet %s nexthop %s dir any' % (subnet, nh))

        self.createTunnels()

        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet'][0]
            vr_nexthop = self.bgp_on_vr[str(key)]['subnet'][1]
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_nexthop)

        for key in self.ospf_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_ospf = self.ospf_on_vr[str(key)]
            vr_subnet = self.ospf_on_vr[str(key)]['subnet'][0]
            vr_nexthop = self.ospf_on_vr[str(key)]['subnet'][1]
            self.step.genStep("Configure OSPF on VR: %s" % vr_name)
            configVROSPF(vr_sess, vr_ospf)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_nexthop)

        for key in self.bgp_on_sp:
            sp = int(key)
            sp_bgp = self.bgp_on_sp[str(key)]
            self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configBGP(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

        for key in self.ospf_on_sp:
            sp = int(key)
            sp_ospf = self.ospf_on_sp[str(key)]
            self.step.genStep("Config OSPF on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configOSPF(sp, self.spsessions[sp], sp_ospf)

        self.step.genStep("Config Spirent BGP to advertise 30k static routes")
        self.step.genStep(("BGP Routes: " + lab_credentials.get('ip_2588') + "/32 - " + lab_credentials.get('ip_2590') + "/32"))
        self.spirentInit(self.stc)

        self.step.genStep("Sleep 60 seconds for BGP/OSPF session to be Established and exchange routes")
        time.sleep(5)

        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify BGP state on appliance: %s" % name)
            for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                self.step.genStep("Verify BGP Peer [%s] state should be: %s" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], self.expected_state[0])
                assert_true(ret)

        for key in self.ospf_on_sp:
            sp = int(key)
            self.step.genStep("Verify OSPF on appliance: %s" % self.sp_names[sp])
            time.sleep(5)
            ospf_summary = self.spsessions[sp].execute('show ospf summary')
            ospf_enable = re.findall(r'OSPF Enabled\s+:\s+(.\w+)', ospf_summary, re.M)[0]
            ospf_state = re.findall(r'OSPF State\s+:\s+(.*\w+)', ospf_summary, re.M)[0]
            self.step.genStep("OSPF State: %s, Expected: Up" % ospf_state)
            assert_equal(ospf_state.strip(), 'Up')
            if ospf_enable == 'true':
                exp_nbr_state = 'Full'
                ospf_neighbors = self.spsessions[sp].execute('show ospf neighbors')
                ospf_nbr_state = re.findall(r'Neighbor Operation Status\s+:\s+(.\w+)', ospf_neighbors, re.M)[0]
                self.step.genStep("OSPF Neighbors State: %s, Expected: %s" % (ospf_nbr_state, exp_nbr_state))
                assert_equal(ospf_nbr_state, exp_nbr_state)

        self.step.genStep("Verify bgp learned routes from spirent peer")
        time.sleep(5)
        self.verifyBGPLearnedFromSpirent()

        self.step.genStep("Verify bgp learned routes are sub shared to remote SP peer(s).")
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Admin Down BGP peer that advertises these routes")
        self.step.genInfo(self.spsessions[0].execute('show clock'))
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vrt_ip)
        time.sleep(15)
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vrt_ip, self.expected_state[1])
        assert_true(ret)

        self.step.genStep("Verify all routes are removed from all the peers")
        time.sleep(60)
        self.verifyBGPLearnedFromSpirent(0)
        time.sleep(60)
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Admin UP the BGP peer")
        self.step.genInfo(self.spsessions[0].execute('show clock'))
        self.spsessions[0].execute('bgp neighbor %s enable' % self.vrt_ip)
        time.sleep(15)
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vrt_ip, self.expected_state[0])
        assert_true(ret)

        self.step.genStep("Verify routes are re-advertised to all peers")
        time.sleep(60)
        self.verifyBGPLearnedFromSpirent()
        time.sleep(60)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Disable BGP")
        self.step.genInfo(self.spsessions[0].execute('show clock'))
        self.spsessions[0].execute('bgp disable', timeout=60)
        time.sleep(15)

        self.step.genStep("Verify all BGP learned routes are removed from all peers.")
        self.verifyBGPLearnedFromSpirent(0)
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Local & OSPF learned routes should still advertised to all peers.")
        self.verifyLocalAdvertisedToRemoteSP(1)
        self.verifyOSPFAdvertisedToRemoteSP(1)

        self.step.genStep("Enable BGP")
        self.step.genInfo(self.spsessions[0].execute('show clock'))
        self.spsessions[0].execute('bgp enable')
        time.sleep(15)

        self.step.genStep("Verify all BGP learned routes are re-advertised.")
        time.sleep(5)
        self.verifyBGPLearnedFromSpirent()
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Remove the LAN interface(which bgp peer advertises 30k routes) from deployment page;")
        self.spsessions[0].execute('no system router rtr1')
        time.sleep(15)

        self.step.genStep("Verify all learned routes from this BGP peer are removed from subnet share.")
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Readd the interface")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + (" /24 nexthop 0.0.0.0 vlan 0")))
        time.sleep(15)

        self.step.genStep("Verify BGP establishes and learned routes are advertised.")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vrt_ip, self.expected_state[0])
        assert_true(ret)
        time.sleep(5)
        self.verifyBGPLearnedFromSpirent()
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Admin Down the LAN interface(which bgp peer advertises 30k routes) from Interface page;")
        self.adminDownAdminUpLanInterface(0)
        time.sleep(5)

        self.step.genStep("Verify all learned routes from this BGP peer are removed from subnet share.")
        self.verifyBGPLearnedFromSpirent(0)
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Admin UP the interface")
        self.adminDownAdminUpLanInterface(1)
        time.sleep(5)

        self.step.genStep("Verify bgp learned routes are re-advertised.")
        time.sleep(5)
        self.verifyBGPLearnedFromSpirent()
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Add sub interface with some IP.")
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_0231') + (" /24 nexthop 0.0.0.0 vlan 0")))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_0231') + " inbound-max-bw 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_0231') + " outbound-max-bw 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_0231') + " security-mode 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_0231') + " zone 0"))
        time.sleep(15)

        self.step.genStep("Verify sp still adv all BGP learned routes and newly added subnet to remote peers.")
        self.verifyBGPLearnedAdvertisedToRemoteSP()
        self.verifySubInterfaceAdvertisedToRemoteSP(1)

        self.step.genStep("Remove sub interface")
        self.spsessions[0].execute("no system router rtr1")
        time.sleep(10)
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + (" /24 nexthop 0.0.0.0 vlan 0")))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + " inbound-max-bw 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + " outbound-max-bw 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + " security-mode 0"))
        self.spsessions[0].execute(("system router rtr1 ip " + lab_credentials.get('ip_1243') + " zone 0"))
        time.sleep(15)

        self.step.genStep("Verify BGP learned routes are still advertised")
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("But sub interface route is removed from sub share.")
        self.verifySubInterfaceAdvertisedToRemoteSP(0)

        self.step.genStep("Disable subnet sharing")
        configSubnetsSharing(self.spsessions[0], 'disable')
        time.sleep(5)

        self.step.genStep("Verify appliance does not advertise any routes to peers.")
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)
        self.verifyLocalAdvertisedToRemoteSP(0)
        self.verifyOSPFAdvertisedToRemoteSP(0)

        self.step.genStep("Enable subnet sharing")
        configSubnetsSharing(self.spsessions[0], 'enable')
        time.sleep(5)

        self.step.genStep("Verify appliance re-advertised all routes to peers.")
        time.sleep(5)
        self.verifyBGPLearnedAdvertisedToRemoteSP()
        self.verifyLocalAdvertisedToRemoteSP(1)
        self.verifyOSPFAdvertisedToRemoteSP(1)

        self.step.genStep("Disable 'Automatically advertise local LAN subnets'")
        configLocalSubnetsSharing(self.spsessions[0], 'disable', 'lan')
        time.sleep(5)

        self.step.genStep("Verify appliance removes all local LAN subnets from subnet shared")
        exp_ss_cnt = 0
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 30):
            lan_rt_cmd = ("sc sh subnet learned | grep '" + lab_credentials.get('ip_1242') + "/24' | wc -l")
            exp_ss_cnt = self.spsessions[1].execute(lan_rt_cmd)
            if int(exp_ss_cnt) == 0:
                break
            time.sleep(10)
        applianceShellToCli(self.spsessions[1])
        assert_equal(int(exp_ss_cnt), 0)

        self.step.genStep("And only advertises BGP (and OSPF) learned routes to remote peers.")
        self.verifyBGPLearnedAdvertisedToRemoteSP()
        self.verifyOSPFAdvertisedToRemoteSP(1)

        self.step.genStep("Disable 'Redistribute BGP routes to SP peers'")
        if self.is_821x:
            # subnet shared out deny bgp learned routes
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'bgp':
                    ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'deny'
            res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss_out: %s" % res_ss_out)
        else:
            self.spsessions[0].execute('system auto-subnet bgp-redistribute disable')
        # configSubnetsSharing(self.spsessions[0], 'disable')
        # time.sleep(30)
        # configSubnetsSharing(self.spsessions[0], 'enable')
        time.sleep(30)

        self.step.genStep("Verify BGP learned routes are not advertised to remote peers.")
        self.verifyBGPLearnedFromSpirent()
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Enable 'Redistribute BGP routes to SP peers'")
        if self.is_821x:
            # subnet shared out deny bgp learned routes
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'bgp':
                    ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'permit'
            res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss_out: %s" % res_ss_out)
        else:
            self.spsessions[0].execute('system auto-subnet bgp-redistribute enable')
        configSubnetsSharing(self.spsessions[0], 'disable')
        time.sleep(30)
        configSubnetsSharing(self.spsessions[0], 'enable')
        time.sleep(30)

        self.step.genStep("Verify BGP learned routes are advertised to remote peers.")
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Reboot the appliance that advertises 30k plus routes")
        self.spsessions[0].execute('wr m', timeout=60)
        time.sleep(15)
        self.spsessions[0].execute('reboot', timeout=60)
        time.sleep(15)

        self.step.genStep("Verify remote appliance remove all routes.")
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Wait appliance become reachable again after reboot")
        session.waitForAppliancesToReboot([self.spsessions[0]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        time.sleep(5)

        self.step.genStep("Verify BGP establishes")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vrt_ip, self.expected_state[0])
        assert_true(ret)

        self.step.genStep("Once appliance advertises 30k plus routes to all peers;")
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Admin down underlay tunnel(s)")
        self.spsessions[0].execute('interface tunnel a2c admin down', timeout=60)
        time.sleep(15)

        self.step.genStep("Verify all routes removed from subnet share immediately.")
        self.verifyBGPLearnedAdvertisedToRemoteSP(0)

        self.step.genStep("Admin up underlay tunnel(s) again")
        self.spsessions[0].execute('interface tunnel a2c admin up', timeout=60)
        time.sleep(15)

        self.step.genStep("Appliance should advertises 30k plus routes to all peers;")
        self.verifyBGPLearnedAdvertisedToRemoteSP()

        self.step.genStep("Change BGP peer Input Metric to be 60")
        # self.spsessions[0].execute('bgp neighbor <redacted-ip> inbound-med 60', timeout=60)
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vrt_ip, 60)
        time.sleep(60)

        self.step.genStep("Verify all bgp learned routes shows new metric 60")
        exp_metric = 55
        applianceCliToShell(self.spsessions[0])
        rt_output = self.spsessions[0].execute(("sc show subnet bgp | grep '" + lab_credentials.get('ip_2589') + "/32'"), timeout=60)
        # <redacted-ip>/32 <redacted-ip> 55 627673 0 65535:65283 105 LRN_BGP/EBGP,<redacted-ip> ADV,ADV_OSPF,ADV_BGP
        rt_rows = rt_output.splitlines()
        for rt_line in rt_rows:
            rt_dict = [_f for _f in rt_line.strip().split(' ') if _f]
            if rt_dict[0] == (lab_credentials.get('ip_2589') + '/32'):
                exp_metric = int(rt_dict[2])
                break
        applianceShellToCli(self.spsessions[0])
        assert_equal(exp_metric, 60)

        self.step.genStep("Verify appliance redistributes all these routes to remote peers with new metric 60.")
        exp_metric = 55
        applianceCliToShell(self.spsessions[1])
        rt_output = self.spsessions[1].execute(("sc show subnet bgp | grep '" + lab_credentials.get('ip_2589') + "/32'"), timeout=60)
        # <redacted-ip>/32 55 627673 0 65535:65283 105 LRN_SPS,<redacted-ip>,LRN_BGP/EBGP ADV_OSPF,ADV_BGP
        rt_rows = rt_output.splitlines()
        for rt_line in rt_rows:
            rt_dict = [_f for _f in rt_line.strip().split(' ') if _f]
            if rt_dict[0] == (lab_credentials.get('ip_2589') + '/32'):
                exp_metric = int(rt_dict[1])
                break
        applianceShellToCli(self.spsessions[1])
        assert_equal(exp_metric, 60)

        self.step.genStep("You want to search for tunneld.ERR in the log")
        self.step.genStep("And if there is one then bug should be log against that error")
        self.step.genStep('watch -n 1 "grep .ERR /var/log/messages | tail -n 10" ')
        applianceCliToShell(self.spsessions[0])
        rt_error = self.spsessions[0].execute("grep tunneld.ERR /var/log/messages")
        applianceShellToCli(self.spsessions[0])
        # assert_equal(rt_error.count('tunneld.ERR'), 0)
        # check if exist other error instead of highwater
        is_not_high_water_err = False
        rt_rows = rt_error.splitlines()
        for rt_line in rt_rows:
            if 'highwater' not in rt_line.strip().lower():
                self.step.genInfo(rt_line)
                is_not_high_water_err = True
                break
        assert_false(is_not_high_water_err)

    def verifyBGPLearnedFromSpirent(self, exp_cnt=28500):
        self.step.genStep("verifyBGPLearnedFromSpirent, exp_cnt: %s" % exp_cnt)
        exp_ss_cnt = 0
        cmd_local = ("sc sh subnet bgp | grep '" + lab_credentials.get('ip_1244') + "' | wc -l")
        is_bgp_learned_from_spirent_expected = False
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 61):
            exp_ss_cnt = self.spsessions[0].execute(cmd_local)
            # Expected BGP-Learned route from spirent should more than 28400 but less than 28500(high water alarm)
            if (28400 <= int(exp_ss_cnt) <= exp_cnt) or (int(exp_ss_cnt) == exp_cnt == 0):
                is_bgp_learned_from_spirent_expected = True
                break
            else:
                time.sleep(30)
        applianceShellToCli(self.spsessions[0])
        assert_true(is_bgp_learned_from_spirent_expected)

    def verifyBGPLearnedAdvertisedToRemoteSP(self, exp_cnt=28500):
        self.step.genStep("verifyBGPLearnedAdvertisedToRemoteSP, exp_cnt: %s" % exp_cnt)
        exp_ss_cnt = 0
        cmd_remote = ("sc sh subnet bgp | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + "' | grep '62.82.' | wc -l")
        is_bgp_learned_adv_to_remote_sp_expected = False
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 61):
            exp_ss_cnt = self.spsessions[1].execute(cmd_remote)
            # Expected BGP-Learned route adv to remote sp should more than 28400 but less than 28500(high water alarm)
            if (28400 <= int(exp_ss_cnt) <= exp_cnt) or (int(exp_ss_cnt) == exp_cnt == 0):
                is_bgp_learned_adv_to_remote_sp_expected = True
                break
            else:
                time.sleep(30)
        applianceShellToCli(self.spsessions[1])
        assert_true(is_bgp_learned_adv_to_remote_sp_expected)

    def verifyLocalAdvertisedToRemoteSP(self, exp_cnt=1):
        self.step.genStep("verifyLocalAdvertisedToRemoteSP, exp_cnt: %s" % exp_cnt)
        applianceCliToShell(self.spsessions[1])
        # NO space after the tunnel ip(<redacted-ip>) since VXOA <redacted-ip>_84448
        # exp_ss_cnt = self.spsessions[1].execute("sc sh subnet learned | grep 'LRN_SPS,<redacted-ip> ' | wc -l")
        sp1_st_cmd = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + "' | grep '" + lab_credentials.get('ip_1239') + "/24' | wc -l")
        exp_ss_cnt = self.spsessions[1].execute(sp1_st_cmd)
        applianceShellToCli(self.spsessions[1])
        if exp_cnt == 0:
            assert_equal(int(exp_ss_cnt), 0)
        else:
            assert_true(int(exp_ss_cnt) >= exp_cnt)

    def verifyOSPFAdvertisedToRemoteSP(self, exp_cnt=1):
        self.step.genStep("verifyOSPFAdvertisedToRemoteSP, exp_cnt: %s" % exp_cnt)
        applianceCliToShell(self.spsessions[1])
        exp_ss_cnt = self.spsessions[1].execute(("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + ",LRN_OSPF' | wc -l"))
        applianceShellToCli(self.spsessions[1])
        if exp_cnt == 0:
            assert_equal(int(exp_ss_cnt), 0)
        else:
            assert_true(int(exp_ss_cnt) >= exp_cnt)

    def verifySubInterfaceAdvertisedToRemoteSP(self, exp_cnt=1):
        self.step.genStep("verifySubInterfaceAdvertisedToRemoteSP, exp_cnt: %s" % exp_cnt)
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 21):
            exp_ss_cnt = self.spsessions[1].execute("sc sh subnet learned | grep '6.60.61.' | wc -l")
            if (int(exp_ss_cnt) >= exp_cnt == 1) or (int(exp_ss_cnt) == exp_cnt == 0):
                exp_ss_cnt = exp_cnt
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.spsessions[1])
        assert_equal(int(exp_ss_cnt), exp_cnt)

    def adminDownAdminUpLanInterface(self, status=1):
        if_state = 'Disconnected' if status == 0 else 'Connected'
        self.step.genStep("Change the VM bgp3-ecva 'Network adapter 3' Status to be: %s" % if_state)
        if_cmd = "vim-cmd vmsvc/device.connection %s %s %s" % (self.vm_id, self.vm_na_key_lan0, int(status))
        self.vmware_sess.execute(if_cmd)
        time.sleep(30)
        self.step.genStep("Verify interface lan0 status")
        ret = self.spsessions[0].execute('sh interface lan0')
        self.step.genInfo(ret)

    def spirentInit(self, stc):
        self.step.genStep("Spirent init ...")
        stc.config('automationoptions', logTo='stdout', logLevel='WARN')

        #self.stc.config(sys.path[0], ['//<redacted-ip>/1/1'])
        resultsDir = sys.path[0]
        spirent_host=self.drive_data['spirent_host'][0]
        portLocations = ['//{}/1/1'.format(spirent_host)]

        stc.config('system1', IsLoadingFromConfiguration='true')
        system1 = "system1"
        stc.config('system1', \
                    InSimulationMode="FALSE", \
                    UseSmbMessaging="FALSE", \
                    ApplicationName="TestCenter", \
                    TSharkPath="", \
                    Active="TRUE", \
                    LocalActive="TRUE", \
                    Name="StcSystem 1")

        Project_1 = stc.create("project", \
                                TableViewData="", \
                                TestMode="L2L3", \
                                SelectedTechnologyProfiles="", \
                                Active="TRUE", \
                                LocalActive="TRUE", \
                                Name="Project 1")

        Port_1 = stc.create("Port", under=Project_1, \
                            location=portLocations[0], \
                            UseDefaultHost="TRUE", \
                            AppendLocationToPortName="TRUE", \
                            Layer3Type="IPV4", \
                            PortGroupSize="1", \
                            TestModuleProfile="Default", \
                            Active="TRUE", \
                            LocalActive="TRUE", \
                            Name="Port //1/1 [sqabgp3-ecva/lan0]")

        Tags_1 = (stc.get(Project_1, 'children-Tags')).split(' ')[0]
        stc.config(Tags_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Tags 1")

        Tag_1 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Host")

        Tag_2 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Router")

        Tag_3 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Client")

        Tag_4 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Server")

        Tag_5 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Core")

        Tag_6 = stc.create("Tag", under=Tags_1, \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="Edge")

        TestInfo_1 = (stc.get(Project_1, 'children-TestInfo')).split(' ')[0]
        stc.config(TestInfo_1, \
                   OwnerDisplayName="", \
                   TestName="", \
                   Description="", \
                   UserTags="", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="TestInfo 1")

        FrameLengthDistribution_1 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="Default")

        FrameLengthDistributionSlot_1 = \
        (stc.get(FrameLengthDistribution_1, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_1, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="40", \
                   MinFrameLength="40", \
                   MaxFrameLength="41", \
                   Weight="7", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 5")

        FrameLengthDistributionSlot_2 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_1, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="576", \
                                                   MinFrameLength="575", \
                                                   MaxFrameLength="577", \
                                                   Weight="4", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 6")

        FrameLengthDistributionSlot_3 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_1, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="1500", \
                                                   MinFrameLength="1499", \
                                                   MaxFrameLength="1500", \
                                                   Weight="1", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 7")

        FrameLengthDistribution_2 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="Spirent")

        FrameLengthDistributionSlot_4 = \
        (stc.get(FrameLengthDistribution_2, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_4, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="40", \
                   MinFrameLength="40", \
                   MaxFrameLength="41", \
                   Weight="5867", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 13")

        FrameLengthDistributionSlot_5 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_2, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="44", \
                                                   MinFrameLength="43", \
                                                   MaxFrameLength="45", \
                                                   Weight="200", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 14")

        FrameLengthDistributionSlot_6 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_2, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="576", \
                                                   MinFrameLength="575", \
                                                   MaxFrameLength="577", \
                                                   Weight="2366", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 15")

        FrameLengthDistributionSlot_7 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_2, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="1500", \
                                                   MinFrameLength="1499", \
                                                   MaxFrameLength="1500", \
                                                   Weight="1567", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 16")

        FrameLengthDistribution_3 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="4-Point")

        FrameLengthDistributionSlot_8 = \
        (stc.get(FrameLengthDistribution_3, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_8, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="40", \
                   MinFrameLength="40", \
                   MaxFrameLength="41", \
                   Weight="55", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 8")

        FrameLengthDistributionSlot_9 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_3, \
                                                   FrameLengthMode="FIXED", \
                                                   FixedFrameLength="576", \
                                                   MinFrameLength="575", \
                                                   MaxFrameLength="577", \
                                                   Weight="15", \
                                                   Active="TRUE", \
                                                   LocalActive="TRUE", \
                                                   Name="FrameLengthDistributionSlot 9")

        FrameLengthDistributionSlot_10 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_3, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="1500", \
                                                    MinFrameLength="1499", \
                                                    MaxFrameLength="1500", \
                                                    Weight="10", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 10")

        FrameLengthDistributionSlot_11 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_3, \
                                                    FrameLengthMode="RANDOM", \
                                                    FixedFrameLength="730", \
                                                    MinFrameLength="40", \
                                                    MaxFrameLength="1500", \
                                                    Weight="20", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 11")

        FrameLengthDistribution_4 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="TCPv4")

        FrameLengthDistributionSlot_12 = \
        (stc.get(FrameLengthDistribution_4, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_12, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="72", \
                   MinFrameLength="71", \
                   MaxFrameLength="73", \
                   Weight="5867", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 17")

        FrameLengthDistributionSlot_13 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_4, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="74", \
                                                    MinFrameLength="73", \
                                                    MaxFrameLength="75", \
                                                    Weight="200", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 18")

        FrameLengthDistributionSlot_14 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_4, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="576", \
                                                    MinFrameLength="575", \
                                                    MaxFrameLength="577", \
                                                    Weight="2366", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 19")

        FrameLengthDistributionSlot_15 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_4, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="1500", \
                                                    MinFrameLength="1499", \
                                                    MaxFrameLength="1500", \
                                                    Weight="1567", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 20")

        FrameLengthDistribution_5 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="IPSEC")

        FrameLengthDistributionSlot_16 = \
        (stc.get(FrameLengthDistribution_5, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_16, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="72", \
                   MinFrameLength="71", \
                   MaxFrameLength="73", \
                   Weight="5867", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 21")

        FrameLengthDistributionSlot_17 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_5, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="74", \
                                                    MinFrameLength="73", \
                                                    MaxFrameLength="75", \
                                                    Weight="200", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 22")

        FrameLengthDistributionSlot_18 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_5, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="576", \
                                                    MinFrameLength="575", \
                                                    MaxFrameLength="577", \
                                                    Weight="2366", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 23")

        FrameLengthDistributionSlot_19 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_5, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="1400", \
                                                    MinFrameLength="1399", \
                                                    MaxFrameLength="1401", \
                                                    Weight="1567", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 24")

        FrameLengthDistribution_6 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="JMIX Downstream")

        FrameLengthDistributionSlot_20 = \
        (stc.get(FrameLengthDistribution_6, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_20, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="60", \
                   MinFrameLength="59", \
                   MaxFrameLength="61", \
                   Weight="3", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 53")

        FrameLengthDistributionSlot_21 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_6, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="120", \
                                                    MinFrameLength="119", \
                                                    MaxFrameLength="121", \
                                                    Weight="4", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 54")

        FrameLengthDistributionSlot_22 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_6, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="576", \
                                                    MinFrameLength="575", \
                                                    MaxFrameLength="577", \
                                                    Weight="1", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 55")

        FrameLengthDistributionSlot_23 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_6, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="1500", \
                                                    MinFrameLength="1499", \
                                                    MaxFrameLength="1500", \
                                                    Weight="5", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 56")

        FrameLengthDistribution_7 = stc.create("FrameLengthDistribution", under=Project_1, \
                                               Seed="10900842", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="JMIX Upstream")

        FrameLengthDistributionSlot_24 = \
        (stc.get(FrameLengthDistribution_7, 'children-FrameLengthDistributionSlot')).split(' ')[0]
        stc.config(FrameLengthDistributionSlot_24, \
                   FrameLengthMode="FIXED", \
                   FixedFrameLength="60", \
                   MinFrameLength="59", \
                   MaxFrameLength="61", \
                   Weight="7", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FrameLengthDistributionSlot 49")

        FrameLengthDistributionSlot_25 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_7, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="120", \
                                                    MinFrameLength="119", \
                                                    MaxFrameLength="121", \
                                                    Weight="8", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 50")

        FrameLengthDistributionSlot_26 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_7, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="576", \
                                                    MinFrameLength="575", \
                                                    MaxFrameLength="577", \
                                                    Weight="1", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 51")

        FrameLengthDistributionSlot_27 = stc.create("FrameLengthDistributionSlot", under=FrameLengthDistribution_7, \
                                                    FrameLengthMode="FIXED", \
                                                    FixedFrameLength="1500", \
                                                    MinFrameLength="1499", \
                                                    MaxFrameLength="1500", \
                                                    Weight="3", \
                                                    Active="TRUE", \
                                                    LocalActive="TRUE", \
                                                    Name="FrameLengthDistributionSlot 52")

        CustomFillPattern_1 = stc.create("CustomFillPattern", under=Project_1, \
                                         PatternData="0", \
                                         Active="TRUE", \
                                         LocalActive="TRUE", \
                                         Name="Pattern 1")

        DeviceAddrOptions_1 = (stc.get(Project_1, 'children-DeviceAddrOptions')).split(' ')[0]
        stc.config(DeviceAddrOptions_1, \
                   NextIpv4=(lab_credentials.get('ip_3004')), \
                   Ipv4Increment=(lab_credentials.get('ip_0001')), \
                   DefaultIpv4Prefix="24", \
                   NextIpv6=(lab_credentials.get('ip6_0086')), \
                   Ipv6Increment=(lab_credentials.get('ip6_0004')), \
                   DefaultIpv6Prefix="64", \
                   NextMac=("00:10:94:00:00:02"), \
                   MacIncrement=("00:00:00:00:00:01"), \
                   NextRouterId=(lab_credentials.get('ip_2972')), \
                   RouterIdIncrement=(lab_credentials.get('ip_0001')), \
                   NextIpv6RouterId=(lab_credentials.get('ip6_0065')), \
                   Ipv6RouterIdIncrement=(lab_credentials.get('ip6_0004')), \
                   NextWwn=(lab_credentials.get('ip6_0025')), \
                   WwnIncrement=(lab_credentials.get('ip6_0003')), \
                   UseForDeviceGenConfigExpand="TRUE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="DeviceAddrOptions 1")

        Ieee80211PhyOptions_1 = (stc.get(Project_1, 'children-Ieee80211PhyOptions')).split(' ')[0]
        stc.config(Ieee80211PhyOptions_1, \
                   SelectedRegion="USA", \
                   AutoConnect="FALSE", \
                   ScanDuration="10", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Ieee80211PhyOptions 1")

        PhyOptions_1 = (stc.get(Project_1, 'children-PhyOptions')).split(' ')[0]
        stc.config(PhyOptions_1, \
                   EnableCompensationMode="FALSE", \
                   Enable8023brSwitch="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PhyOptions 1")

        TestResultSetting_1 = (stc.get(Project_1, 'children-TestResultSetting')).split(' ')[0]
        stc.config(TestResultSetting_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="TestResultSetting 1")

        PortOptions_1 = (stc.get(Project_1, 'children-PortOptions')).split(' ')[0]
        stc.config(PortOptions_1, \
                   ReleaseMode="FULL_RESET", \
                   AggregatorResult="AGGREGATED", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Port Options 1")

        RealismOptions_1 = (stc.get(Project_1, 'children-RealismOptions')).split(' ')[0]
        stc.config(RealismOptions_1, \
                   RealismMode="NORMAL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Realism Options 1")

        TrafficOptions_1 = (stc.get(Project_1, 'children-TrafficOptions')).split(' ')[0]
        stc.config(TrafficOptions_1, \
                   TrafficStartMode="ASYNCHRONOUS", \
                   TrafficStartInterval="0", \
                   TrafficStartIntervalUnit="UNITOF64US", \
                   TrafficStreamIDStartIndex="1", \
                   DeleteInactiveStreamsFromMemory="FALSE", \
                   EnableGlobalAnalyzerPreload="FALSE", \
                   TSharkPath="None", \
                   ExcludeEthernetFcs="TRUE", \
                   SmoothenRandomLength="FALSE", \
                   UniqueRandomLengthSeedPerPort="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="TrafficOptions 1")

        GroupHistogram_1 = (stc.get(Project_1, 'children-GroupHistogram')).split(' ')[0]
        stc.config(GroupHistogram_1, \
                   ActiveGroupHistogramMode="DISABLED_MODE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Group Histogram 1")

        ResultOptions_1 = (stc.get(Project_1, 'children-ResultOptions')).split(' ')[0]
        stc.config(ResultOptions_1, \
                   ResultViewMode="BASIC", \
                   ColumnFilterMode="BASIC", \
                   ShowWarningMessage="TRUE", \
                   StopTrafficBeforeClearingResults="FALSE", \
                   StopAnalyzerBeforeClearingResults="FALSE", \
                   SyncClearResults="FALSE", \
                   TimedRefreshResultViewMode="PERIODIC", \
                   TimedRefreshInterval="1", \
                   CollectStrayFrame="FALSE", \
                   PreambleByteLength="8", \
                   IfgByteLength="12", \
                   JitterMode="RFC3393ABSOLUTEVALUE", \
                   DeleteAllAnalyzerStreams="FALSE", \
                   SaveAtEotProperties="", \
                   TxPortExpectMCastTrafficSentFromSelf="FALSE", \
                   SaveOnlyCountersFromResultViewMode="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ResultOptions 1")

        LabelBindingGlobalConfig_1 = (stc.get(Project_1, 'children-LabelBindingGlobalConfig')).split(' ')[0]
        stc.config(LabelBindingGlobalConfig_1, \
                   SubscriptionInterval="5", \
                   LabelResolutionMode="PER_SESSION_LABEL_RESOLUTION", \
                   SelectDeactivedTunnelForData="TRUE", \
                   EnableTransmitUnresolvedStream="TRUE", \
                   EnableStaticPwAttachmentGroupId="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="LabelBindingGlobalConfig 1")

        MplsTpGlobalConfig_1 = (stc.get(Project_1, 'children-MplsTpGlobalConfig')).split(' ')[0]
        stc.config(MplsTpGlobalConfig_1, \
                   FMChannelType="88", \
                   PWChannelType="34", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MplsTpGlobalConfig 1")

        L2LearningConfig_1 = (stc.get(Project_1, 'children-L2LearningConfig')).split(' ')[0]
        stc.config(L2LearningConfig_1, \
                   Rate="1000", \
                   RepeatCount="3", \
                   LearningStartDelay="1", \
                   L2FrameSize="SAME_AS_STREAM", \
                   L2FrameSizeFixed="128", \
                   EncapOption="USE_TX_ENCAP", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="L2LearningConfig 1")

        ArpNdConfig_1 = (stc.get(Project_1, 'children-ArpNdConfig')).split(' ')[0]
        stc.config(ArpNdConfig_1, \
                   LearningRate="250", \
                   MaxBurst="16", \
                   EnableCyclicArp="TRUE", \
                   DuplicateGatewayDetection="TRUE", \
                   RetryCount="3", \
                   TimeOut="1000", \
                   EnableUniqueMacAddrInReply="FALSE", \
                   EnableUniqueMacPattern="2222", \
                   ProcessGratuitousArpRequests="TRUE", \
                   UpdateDestMacUponNonGratuitousArpRequestsReceived="FALSE", \
                   ProcessUnsolicitedArpReplies="TRUE", \
                   EnableAutoArp="FALSE", \
                   ApplyConfiguredGatewayMac="FALSE", \
                   SetArpNdNoExpire="FALSE", \
                   IgnoreFailures="TRUE", \
                   UseLinkLocalAddrForNeighborDiscovery="FALSE", \
                   UseConfiguredLinkLocalAddrForNeighborDiscovery="FALSE", \
                   UseLinklayerCacheInStack="FALSE", \
                   UseGatewayForTarget="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ArpNdConfig 1")

        BgpGlobalConfig_1 = (stc.get(Project_1, 'children-BgpGlobalConfig')).split(' ')[0]
        stc.config(BgpGlobalConfig_1, \
                   SequentialStartup="DISABLE", \
                   StaggerOpen="100", \
                   StaggerClose="100", \
                   ConnectionRetryInterval="30", \
                   ConnectionRetryCount="100", \
                   UpdateCount="2000", \
                   UpdateDelay="1", \
                   VplsDraftVersion="VERSION_VPLS_4761", \
                   ScalabilityMode="NORMAL", \
                   EnableTcpNoDelay="FALSE", \
                   EnablePackUpdates="TRUE", \
                   TxTcpBufferSize="TCPBUFFER_32KB", \
                   RxTcpBufferSize="TCPBUFFER_32KB", \
                   TcpMaxSegmentSize="1460", \
                   EnableStraightforwardUpdate="FALSE", \
                   IgnoreAttributeErrors="FALSE", \
                   MvpnAutoAdvertiseDelay="1000", \
                   IsEvpnIRB="FALSE", \
                   EvpnIRBMode="ASYMMETRIC", \
                   NextHopFilterMode="DISABLED", \
                   EnableDiscardUpdates="FALSE", \
                   DisablePathMtuDiscovery="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpGlobalConfig 1")

        BgpSrGlobalConfig_1 = (stc.get(BgpGlobalConfig_1, 'children-BgpSrGlobalConfig')).split(' ')[0]
        stc.config(BgpSrGlobalConfig_1, \
                   SrDraftVersion="VERSION_00", \
                   PrefixSidAttrType="40", \
                   Srv6TlvType="4", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpSrGlobalConfig 1")

        BgpSrGlobalBlock_1 = (stc.get(BgpSrGlobalConfig_1, 'children-BgpSrGlobalBlock')).split(' ')[0]
        stc.config(BgpSrGlobalBlock_1, \
                   BlockBase="16000", \
                   BlockRange="1000", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpSrGlobalBlock 1")

        PimGlobalConfig_1 = (stc.get(Project_1, 'children-PimGlobalConfig')).split(' ')[0]
        stc.config(PimGlobalConfig_1, \
                   TriggerHelloDelay="5", \
                   EnablingPruningDelayOption="FALSE", \
                   Tbit="FALSE", \
                   LanPruneDelay="500", \
                   OverrideInterval="2500", \
                   EnablePackGroupRecord="TRUE", \
                   EnableMsgRate="FALSE", \
                   MsgRate="100", \
                   MsgInterval="1", \
                   DisableHelloExpireTimer="FALSE", \
                   DisableHelloRxInNeighborState="FALSE", \
                   DisableIncomingMsgProcessing="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PimGlobalConfig 1")

        IsisGlobalConfig_1 = (stc.get(Project_1, 'children-IsisGlobalConfig')).split(' ')[0]
        stc.config(IsisGlobalConfig_1, \
                   ScalabilityMode="NORMAL", \
                   UseSameSrgb="FALSE", \
                   SrmsPreferenceSubTlvType="24", \
                   Srv6CapabilitySubTlvType="25", \
                   Srv6LocatorTlvType="27", \
                   Srv6EndSidSubTlvType="5", \
                   Srv6EndXSidSubTlvType="43", \
                   Srv6LanEndXSidSubTlvType="44", \
                   SrNodeMsdSubTlvType="23", \
                   SrLinkMsdSubTlvType="15", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="IsisGlobalConfig 1")

        IsisPlsbGlobalConfig_1 = (stc.get(Project_1, 'children-IsisPlsbGlobalConfig')).split(' ')[0]
        stc.config(IsisPlsbGlobalConfig_1, \
                   PlsbNlpid="143", \
                   PlsbInstanceTlvType="180", \
                   PlsbIsidAddrTlvType="181", \
                   PlsbLinkMetricSubTlvType="17", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="IsisPlsbGlobalConfig 1")

        OtvOptions_1 = (stc.get(Project_1, 'children-OtvOptions')).split(' ')[0]
        stc.config(OtvOptions_1, \
                   UnicastOnlyTransport="FALSE", \
                   OverlayEncapMode="MPLS_GRE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="OTV Project-Level Options 1")

        VxlanGlobalConfig_1 = (stc.get(Project_1, 'children-VxlanGlobalConfig')).split(' ')[0]
        stc.config(VxlanGlobalConfig_1, \
                   EnableVxlanScale="TRUE", \
                   EnableTrafficScaleForEvpnLearning="FALSE", \
                   EnableEvpnOverlayIRB="FALSE", \
                   EvpnOverlayIRBMode="ASYMMETRIC", \
                   DiscardEvpnLearning="FALSE", \
                   EnableDRVForVxlanBindings="FALSE", \
                   EnableEvpnType5VA="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="VxlanGlobalConfig 1")

        PcepGlobalConfig_1 = (stc.get(Project_1, 'children-PcepGlobalConfig')).split(' ')[0]
        stc.config(PcepGlobalConfig_1, \
                   SessionOutStanding="100", \
                   SessionRetryCount="5", \
                   SessionRetryInterval="10", \
                   LSPPerMessage="100", \
                   TCPInterval="500", \
                   PacketAlignToMTU="FALSE", \
                   EnableTCPNoDelay="FALSE", \
                   AssociationObjectClass="100", \
                   UseSRDraft5="FALSE", \
                   ScaleMode="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PcepGlobalConfig 1")

        Ieee8021asGlobalConfig_1 = (stc.get(Project_1, 'children-Ieee8021asGlobalConfig')).split(' ')[0]
        stc.config(Ieee8021asGlobalConfig_1, \
                   ManagementId="12292", \
                   TlvType="32772", \
                   SlaveInfoSetCount="1", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Ieee8021asGlobalConfig 1")

        Dhcpv4Options_1 = (stc.get(Project_1, 'children-Dhcpv4Options')).split(' ')[0]
        stc.config(Dhcpv4Options_1, \
                   TrafficBehavior="REQUIRE_ALL_SESSIONS_BOUND", \
                   EnableServerRouting="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Dhcpv4Options 1")

        Dhcpv6Options_1 = (stc.get(Project_1, 'children-Dhcpv6Options')).split(' ')[0]
        stc.config(Dhcpv6Options_1, \
                   TrafficBehavior="REQUIRE_ALL_SESSIONS_BOUND", \
                   EnableServerRouting="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Dhcpv6Options 1")

        PppoxOptions_1 = (stc.get(Project_1, 'children-PppoxOptions')).split(' ')[0]
        stc.config(PppoxOptions_1, \
                   TrafficBehavior="REQUIRE_ALL_SESSIONS_CONNECTED", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PppoxOptions 1")

        MplsTpOamGlobalConfig_1 = (stc.get(Project_1, 'children-MplsTpOamGlobalConfig')).split(' ')[0]
        stc.config(MplsTpOamGlobalConfig_1, \
                   LmrRxFCfStart="1", \
                   LmrRxFCfStep="1", \
                   LmrTxFCbStart="1", \
                   LmrTxFCbStep="1", \
                   LmmTxFCfOffset="0", \
                   LmrRxFCfOffset="0", \
                   LmrTxFCbOffset="0", \
                   CcOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LbmOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LbrOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   TstOptionalTlvs="<frame><config><pdus><pdu name=\"proto1\" pdu=\"MPLSTPOAMTLV:TestTLV\"><Length>0040</Length></pdu></pdus></config></frame>", \
                   ChannelType="8902", \
                   EchoTlvsInLmr="FALSE", \
                   EchoTlvsInDmr="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MplsTpOamGlobalConfig 1")

        EoamGlobalConfig_1 = (stc.get(Project_1, 'children-EoamGlobalConfig')).split(' ')[0]
        stc.config(EoamGlobalConfig_1, \
                   DmCommonTimeSource="FALSE", \
                   LmrRxFCfStart="1", \
                   LmrRxFCfStep="1", \
                   LmrTxFCbStart="1", \
                   LmrTxFCbStep="1", \
                   LmmTxFCfOffset="0", \
                   LmrRxFCfOffset="0", \
                   LmrTxFCbOffset="0", \
                   SlrTxFCbStart="1", \
                   SlrTxFCbStep="1", \
                   SlmTxFCfOffset="0", \
                   SlrTxFCbOffset="0", \
                   CcOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LbmOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LbrOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LtmOptionalTlvs="<frame><config><pdus><pdu name=\"proto1\" pdu=\"EOAMTLV:LTMEgrID\"><Length>0000</Length></pdu></pdus></config></frame>", \
                   LtrOptionalTlvs="<frame><config><pdus><pdu name=\"proto1\" pdu=\"EOAMTLV:LTREgrID\"><Length>0000</Length></pdu><pdu name=\"RplyEgr_1\" pdu=\"EOAMTLV:RplyEgr\"><Length>0000</Length></pdu></pdus></config></frame>", \
                   DmmOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   DmrOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LmmOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   LmrOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   SlmOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   SlrOptionalTlvs="<frame><config><pdus /></config></frame>", \
                   ResultTimeUnit="MILLISECONDS", \
                   TestModeType="NORMAL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="EoamGlobalConfig 1")

        VqAnalyzerOptions_1 = (stc.get(Project_1, 'children-VqAnalyzerOptions')).split(' ')[0]
        stc.config(VqAnalyzerOptions_1, \
                   SamplingPeriod="10", \
                   DatabaseFileName="vqAnalyzerTest.db", \
                   AppendDateTime="TRUE", \
                   EnableEotDatabase="TRUE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="VqAnalyzerOptions 1")

        ExternalDeviceOption_1 = (stc.get(Project_1, 'children-ExternalDeviceOption')).split(' ')[0]
        stc.config(ExternalDeviceOption_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ExternalDeviceOption 1")

        Dot1xOptions_1 = (stc.get(Project_1, 'children-Dot1xOptions')).split(' ')[0]
        stc.config(Dot1xOptions_1, \
                   TrafficStartOption="REQUIRE_ALL_SUPPLICANT_AUTH", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Dot1xOptions 1")

        VicGlobalConfig_1 = (stc.get(Project_1, 'children-VicGlobalConfig')).split(' ')[0]
        stc.config(VicGlobalConfig_1, \
                   OpenRequestTlvs="<frame><config><pdus><pdu name=\"ccc1\" pdu=\"VICTLV:CtrlChanCapTLV\"></pdu><pdu name=\"mta1\" pdu=\"VICTLV:MsgTypeArrayTLV\"></pdu><pdu name=\"rlc1\" pdu=\"VICTLV:ResourceLimitCapTLV\"></pdu><pdu name=\"ec1\" pdu=\"VICTLV:EthernetCapTLV\"></pdu><pdu name=\"fc1\" pdu=\"VICTLV:FcoeCapTLV\"></pdu></pdus></config></frame>", \
                   CreateRequestTlvs="<frame><config><pdus><pdu name=\"pi1\" pdu=\"VICTLV:ProvisioningInfoTLV\"><Type>12</Type><Length>0</Length><ProvisioningInfoTypeSpace>00000C</ProvisioningInfoTypeSpace><Info><ProvList name=\"ProvList_0\"><Fixed><NumOfTlvs>0</NumOfTlvs><SubTlvs><FixedSubTlvList name=\"FixedSubTlvList_0\"><ProfileNameTlv><Type>1</Type><Length>0</Length></ProfileNameTlv></FixedSubTlvList><FixedSubTlvList name=\"FixedSubTlvList_1\"><vNicUuidTlv><Type>2</Type><Length>0</Length></vNicUuidTlv></FixedSubTlvList></SubTlvs></Fixed></ProvList></Info></pdu></pdus></config></frame>", \
                   EnableRequestTlvs="<frame><config><pdus></pdus></config></frame>", \
                   SpirentOpenRequestTlvs="<frame><config><pdus><pdu name=\"ccc1\" pdu=\"VICTLV:CtrlChanCapTLV\"></pdu><pdu name=\"mta1\" pdu=\"VICTLV:MsgTypeArrayTLV\"></pdu><pdu name=\"rlc1\" pdu=\"VICTLV:ResourceLimitCapTLV\"></pdu><pdu name=\"ec1\" pdu=\"VICTLV:EthernetCapTLV\"></pdu><pdu name=\"fc1\" pdu=\"VICTLV:FcoeCapTLV\"></pdu></pdus></config></frame>", \
                   SpirentCreateRequestTlvs="<frame><config><pdus><pdu name=\"pi1\" pdu=\"VICTLV:ProvisioningInfoTLV\"></pdu></pdus></config></frame>", \
                   SpirentEnableRequestTlvs="<frame><config><pdus></pdus></config></frame>", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="VIC 1")

        MsdpGlobalConfig_1 = (stc.get(Project_1, 'children-MsdpGlobalConfig')).split(' ')[0]
        stc.config(MsdpGlobalConfig_1, \
                   SessionOutstanding="100", \
                   SessionRetryCount="5", \
                   SessionRetryInterval="10", \
                   SourceActiveAdvertisementTimer="60", \
                   SourceActiveStateTimer="100", \
                   PacketAlignToMTU="FALSE", \
                   ScaleMode="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MsdpGlobalConfig 1")

        ResultDataSet_1 = stc.create("ResultDataSet", under=Project_1, \
                                     PrimaryClass="Port", \
                                     InternalXmlFormatString="", \
                                     ResultFilterMode="1", \
                                     ResultViewDataOutput="FALSE", \
                                     PageNumber="1", \
                                     RecordsPerPage="100", \
                                     NotifyInterval="1000", \
                                     Identifier="Port Traffic\\Basic Traffic Results", \
                                     Persistent="TRUE", \
                                     CreatorId="", \
                                     IsDeprecated="FALSE", \
                                     Path="Port Traffic", \
                                     ResultViewOwner="SYSTEM", \
                                     Description="object://core/Port", \
                                     CustomDisplayName="", \
                                     CustomDisplayPath="Port Traffic and Counters", \
                                     Active="TRUE", \
                                     LocalActive="TRUE", \
                                     Name="Basic Traffic Results")

        ResultQuery_1 = stc.create("ResultQuery", under=ResultDataSet_1, \
                                   ConfigClassId="generator", \
                                   ResultClassId="generatorportresults", \
                                   PropertyIdArray="generatorportresults.totalframecount generatorportresults.totaloctetcount generatorportresults.generatorframecount generatorportresults.generatoroctetcount generatorportresults.generatorsigframecount generatorportresults.generatorundersizeframecount generatorportresults.generatoroversizeframecount generatorportresults.generatorjumboframecount generatorportresults.totalframerate generatorportresults.totaloctetrate generatorportresults.generatorframerate generatorportresults.generatoroctetrate generatorportresults.generatorsigframerate generatorportresults.generatorundersizeframerate generatorportresults.generatoroversizeframerate generatorportresults.generatorjumboframerate generatorportresults.generatorcrcerrorframecount generatorportresults.generatorl3checksumerrorcount generatorportresults.generatorl4checksumerrorcount generatorportresults.generatorcrcerrorframerate generatorportresults.generatorl3checksumerrorrate generatorportresults.generatorl4checksumerrorrate generatorportresults.totalipv4framecount generatorportresults.totalipv6framecount generatorportresults.totalmplsframecount generatorportresults.generatoripv4framecount generatorportresults.generatoripv6framecount generatorportresults.generatorvlanframecount generatorportresults.generatormplsframecount generatorportresults.totalipv4framerate generatorportresults.totalipv6framerate generatorportresults.totalmplsframerate generatorportresults.generatoripv4framerate generatorportresults.generatoripv6framerate generatorportresults.generatorvlanframerate generatorportresults.generatormplsframerate generatorportresults.totalbitrate generatorportresults.generatorbitrate generatorportresults.l1bitcount generatorportresults.l1bitrate generatorportresults.pfcframecount generatorportresults.pfcpri0framecount generatorportresults.pfcpri1framecount generatorportresults.pfcpri2framecount generatorportresults.pfcpri3framecount generatorportresults.pfcpri4framecount generatorportresults.pfcpri5framecount generatorportresults.pfcpri6framecount generatorportresults.pfcpri7framecount generatorportresults.l1bitratepercent", \
                                   ResultOptions="", \
                                   ArchivingOption="NONE", \
                                   InternalCookie="", \
                                   Active="TRUE", \
                                   LocalActive="TRUE", \
                                   Name="ResultQuery 32")

        ResultQuery_2 = stc.create("ResultQuery", under=ResultDataSet_1, \
                                   ConfigClassId="analyzer", \
                                   ResultClassId="analyzerportresults", \
                                   PropertyIdArray="analyzerportresults.totalframecount analyzerportresults.totaloctetcount analyzerportresults.sigframecount analyzerportresults.undersizeframecount analyzerportresults.oversizeframecount analyzerportresults.jumboframecount analyzerportresults.minframelength analyzerportresults.maxframelength analyzerportresults.pauseframecount analyzerportresults.totalframerate analyzerportresults.totaloctetrate analyzerportresults.sigframerate analyzerportresults.undersizeframerate analyzerportresults.oversizeframerate analyzerportresults.jumboframerate analyzerportresults.pauseframerate analyzerportresults.fcserrorframecount analyzerportresults.ipv4checksumerrorcount analyzerportresults.tcpchecksumerrorcount analyzerportresults.udpchecksumerrorcount analyzerportresults.prbsfilloctetcount analyzerportresults.prbsbiterrorcount analyzerportresults.fcserrorframerate analyzerportresults.ipv4checksumerrorrate analyzerportresults.tcpchecksumerrorrate analyzerportresults.udpchecksumerrorrate analyzerportresults.prbsfilloctetrate analyzerportresults.prbsbiterrorrate analyzerportresults.ipv4framecount analyzerportresults.ipv6framecount analyzerportresults.ipv6overipv4framecount analyzerportresults.tcpframecount analyzerportresults.udpframecount analyzerportresults.mplsframecount analyzerportresults.icmpframecount analyzerportresults.vlanframecount analyzerportresults.ipv4framerate analyzerportresults.ipv6framerate analyzerportresults.ipv6overipv4framerate analyzerportresults.tcpframerate analyzerportresults.udpframerate analyzerportresults.mplsframerate analyzerportresults.icmpframerate analyzerportresults.vlanframerate analyzerportresults.trigger1count analyzerportresults.trigger1rate analyzerportresults.trigger2count analyzerportresults.trigger2rate analyzerportresults.trigger3count analyzerportresults.trigger3rate analyzerportresults.trigger4count analyzerportresults.trigger4rate analyzerportresults.trigger5count analyzerportresults.trigger5rate analyzerportresults.trigger6count analyzerportresults.trigger6rate analyzerportresults.trigger7count analyzerportresults.trigger7rate analyzerportresults.trigger8count analyzerportresults.trigger8rate analyzerportresults.combotriggercount analyzerportresults.combotriggerrate analyzerportresults.totalbitrate analyzerportresults.prbsbiterrorratio analyzerportresults.vlanframerate analyzerportresults.l1bitcount analyzerportresults.l1bitrate analyzerportresults.pfcframecount analyzerportresults.fcoeframecount analyzerportresults.pfcframerate analyzerportresults.fcoeframerate analyzerportresults.pfcpri0framecount analyzerportresults.pfcpri1framecount analyzerportresults.pfcpri2framecount analyzerportresults.pfcpri3framecount analyzerportresults.pfcpri4framecount analyzerportresults.pfcpri5framecount analyzerportresults.pfcpri6framecount analyzerportresults.pfcpri7framecount analyzerportresults.pfcpri0quanta analyzerportresults.pfcpri1quanta analyzerportresults.pfcpri2quanta analyzerportresults.pfcpri3quanta analyzerportresults.pfcpri4quanta analyzerportresults.pfcpri5quanta analyzerportresults.pfcpri6quanta analyzerportresults.pfcpri7quanta analyzerportresults.prbserrorframecount analyzerportresults.prbserrorframerate analyzerportresults.userdefinedframecount1 analyzerportresults.userdefinedframerate1 analyzerportresults.userdefinedframecount2 analyzerportresults.userdefinedframerate2 analyzerportresults.userdefinedframecount3 analyzerportresults.userdefinedframerate3 analyzerportresults.userdefinedframecount4 analyzerportresults.userdefinedframerate4 analyzerportresults.userdefinedframecount5 analyzerportresults.userdefinedframerate5 analyzerportresults.userdefinedframecount6 analyzerportresults.userdefinedframerate6 analyzerportresults.avglatency analyzerportresults.minlatency analyzerportresults.maxlatency analyzerportresults.totallatency analyzerportresults.l1bitratepercent analyzerportresults.outseqframecount analyzerportresults.preambletotalbytes analyzerportresults.preambleminlength analyzerportresults.preamblemaxlength analyzerportresults.droppedframecount analyzerportresults.inorderframecount analyzerportresults.reorderedframecount analyzerportresults.duplicateframecount analyzerportresults.lateframecount analyzerportresults.firstarrivaltime analyzerportresults.lastarrivaltime analyzerportresults.correctedrsfecerrorcount analyzerportresults.uncorrectedrsfecerrorcount analyzerportresults.correctedbaserfecerrorcount analyzerportresults.uncorrectedbaserfecerrorcount analyzerportresults.correctedrsfecsymbols analyzerportresults.prersfecserrate analyzerportresults.postrsfecserrate analyzerportresults.prebaserfecserrate analyzerportresults.postbaserfecserrate", \
                                   ResultOptions="", \
                                   ArchivingOption="NONE", \
                                   InternalCookie="", \
                                   Active="TRUE", \
                                   LocalActive="TRUE", \
                                   Name="ResultQuery 33")

        RealTimeResultColumnDefinition_1 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="Port", \
                                                      ColumnPropertyName="PortName", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="70", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 671")

        RealTimeResultColumnDefinition_2 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="GeneratorPortResults", \
                                                      ColumnPropertyName="TotalFrameCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="92", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 672")

        RealTimeResultColumnDefinition_3 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="AnalyzerPortResults", \
                                                      ColumnPropertyName="TotalFrameCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="92", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 673")

        RealTimeResultColumnDefinition_4 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="GeneratorPortResults", \
                                                      ColumnPropertyName="TotalBitCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="122", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 674")

        RealTimeResultColumnDefinition_5 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="AnalyzerPortResults", \
                                                      ColumnPropertyName="TotalBitCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="122", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 675")

        RealTimeResultColumnDefinition_6 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="GeneratorPortResults", \
                                                      ColumnPropertyName="TotalBitRate", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="122", \
                                                      ColumnUnits="5", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 676")

        RealTimeResultColumnDefinition_7 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="AnalyzerPortResults", \
                                                      ColumnPropertyName="TotalBitRate", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="123", \
                                                      ColumnUnits="5", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 677")

        RealTimeResultColumnDefinition_8 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="GeneratorPortResults", \
                                                      ColumnPropertyName="L1BitCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="122", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 678")

        RealTimeResultColumnDefinition_9 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                      ColumnClassName="AnalyzerPortResults", \
                                                      ColumnPropertyName="L1BitCount", \
                                                      ColumnDescription="DescribeMe", \
                                                      ColumnWidth="122", \
                                                      ColumnUnits="0", \
                                                      ColumnPrecision="2", \
                                                      ColumnSortType="NONE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultColumnDefinition 679")

        RealTimeResultColumnDefinition_10 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="L1BitRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="122", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 680")

        RealTimeResultColumnDefinition_11 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="L1BitRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="122", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 681")

        RealTimeResultColumnDefinition_12 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="L1BitRatePercent", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="122", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="3", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 680")

        RealTimeResultColumnDefinition_13 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="L1BitRatePercent", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="122", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="3", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 681")

        RealTimeResultColumnDefinition_14 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="148", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 682")

        RealTimeResultColumnDefinition_15 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorSigFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="167", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 683")

        RealTimeResultColumnDefinition_16 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="SigFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="130", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 684")

        RealTimeResultColumnDefinition_17 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="111", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 685")

        RealTimeResultColumnDefinition_18 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="TotalFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="111", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 686")

        RealTimeResultColumnDefinition_19 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="120", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 687")

        RealTimeResultColumnDefinition_20 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorOctetRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="123", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 688")

        RealTimeResultColumnDefinition_21 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorBitRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="131", \
                                                       ColumnUnits="5", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 689")

        RealTimeResultColumnDefinition_22 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorSigFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="139", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 690")

        RealTimeResultColumnDefinition_23 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="SigFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="102", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 691")

        RealTimeResultColumnDefinition_24 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="FcsErrorFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="197", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 692")

        RealTimeResultColumnDefinition_25 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorCrcErrorFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="201", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 693")

        RealTimeResultColumnDefinition_26 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorL3ChecksumErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="198", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 694")

        RealTimeResultColumnDefinition_27 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorL4ChecksumErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="198", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 695")

        RealTimeResultColumnDefinition_28 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv4ChecksumErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="171", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 696")

        RealTimeResultColumnDefinition_29 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="TcpChecksumErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="168", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 697")

        RealTimeResultColumnDefinition_30 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="UdpChecksumErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="170", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 698")

        RealTimeResultColumnDefinition_31 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PrbsFillOctetCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="148", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 699")

        RealTimeResultColumnDefinition_32 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PrbsBitErrorCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="137", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 700")

        RealTimeResultColumnDefinition_33 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PrbsBitErrorRatio", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="117", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 701")

        RealTimeResultColumnDefinition_34 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="FcsErrorFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="134", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 702")

        RealTimeResultColumnDefinition_35 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorCrcErrorFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="172", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 703")

        RealTimeResultColumnDefinition_36 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorL3ChecksumErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="230", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 704")

        RealTimeResultColumnDefinition_37 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorL4ChecksumErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="230", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 705")

        RealTimeResultColumnDefinition_38 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv4ChecksumErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="164", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 706")

        RealTimeResultColumnDefinition_39 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="TcpChecksumErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="162", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 707")

        RealTimeResultColumnDefinition_40 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="UdpChecksumErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="163", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 708")

        RealTimeResultColumnDefinition_41 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PrbsBitErrorRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="169", \
                                                       ColumnUnits="5", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 709")

        RealTimeResultColumnDefinition_42 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger1Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 710")

        RealTimeResultColumnDefinition_43 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger2Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 711")

        RealTimeResultColumnDefinition_44 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger3Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 712")

        RealTimeResultColumnDefinition_45 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger4Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 713")

        RealTimeResultColumnDefinition_46 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger5Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 714")

        RealTimeResultColumnDefinition_47 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger6Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 715")

        RealTimeResultColumnDefinition_48 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger7Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 716")

        RealTimeResultColumnDefinition_49 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger8Count", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="70", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 717")

        RealTimeResultColumnDefinition_50 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="ComboTriggerCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="87", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 718")

        RealTimeResultColumnDefinition_51 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger1Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 719")

        RealTimeResultColumnDefinition_52 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger2Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 720")

        RealTimeResultColumnDefinition_53 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger3Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 721")

        RealTimeResultColumnDefinition_54 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger4Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 722")

        RealTimeResultColumnDefinition_55 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger5Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 723")

        RealTimeResultColumnDefinition_56 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger6Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 724")

        RealTimeResultColumnDefinition_57 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger7Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 725")

        RealTimeResultColumnDefinition_58 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Trigger8Rate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="89", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 726")

        RealTimeResultColumnDefinition_59 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="ComboTriggerRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="114", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 727")

        RealTimeResultColumnDefinition_60 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalIpv4FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="86", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 728")

        RealTimeResultColumnDefinition_61 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalIpv6FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="88", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 729")

        RealTimeResultColumnDefinition_62 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalMplsFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="91", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 730")

        RealTimeResultColumnDefinition_63 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorIpv4FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="129", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 731")

        RealTimeResultColumnDefinition_64 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorIpv6FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="117", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 732")

        RealTimeResultColumnDefinition_65 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorVlanFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="127", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 733")

        RealTimeResultColumnDefinition_66 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorMplsFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="132", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 734")

        RealTimeResultColumnDefinition_67 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv4FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="125", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 735")

        RealTimeResultColumnDefinition_68 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv6FrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="124", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 736")

        RealTimeResultColumnDefinition_69 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="TcpFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="122", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 737")

        RealTimeResultColumnDefinition_70 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="UdpFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="120", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 738")

        RealTimeResultColumnDefinition_71 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="MplsFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="127", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 739")

        RealTimeResultColumnDefinition_72 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="IcmpFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="125", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 740")

        RealTimeResultColumnDefinition_73 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="VlanFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="113", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 741")

        RealTimeResultColumnDefinition_74 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PfcFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="87", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 742")

        RealTimeResultColumnDefinition_75 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="FcoeFrameCount", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="96", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 743")

        RealTimeResultColumnDefinition_76 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalIpv4FrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="99", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 744")

        RealTimeResultGroupDefinition_1 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="All Groups", \
                                                     GroupId="core://allgroups/", \
                                                     ColumnClassName="Port", \
                                                     ColumnPropertyName="PortName", \
                                                     CountQuery="", \
                                                     SqlString="", \
                                                     UseCustomSqlString="FALSE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 37")

        RealTimeResultColumnDefinition_77 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalIpv6FrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="101", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 38")

        RealTimeResultGroupDefinition_2 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Basic Counters", \
                                                     GroupId="object://customgroup/cded8621-5e71-4a39-afd4-71d9faf37273/Basic Counters", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="TotalFrameCount TotalFrameCount TotalBitCount TotalBitCount TotalBitRate TotalBitRate L1BitCount L1BitCount L1BitRate L1BitRate L1BitRatePercent L1BitRatePercent GeneratorFrameCount GeneratorSigFrameCount SigFrameCount TotalFrameRate TotalFrameRate GeneratorFrameRate GeneratorOctetRate GeneratorBitRate GeneratorSigFrameRate SigFrameRate", \
                                                     CountQuery="", \
                                                     SqlString=" SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', GeneratorPortResults.GeneratorFrameCount AS 'Generator Count (Frames)', GeneratorPortResults.GeneratorSigFrameCount AS 'Generator Sig Count (Frames)', AnalyzerPortResults.SigFrameCount AS 'Rx Sig Count (Frames)', (GeneratorPortResults.TotalOctetCount * 8) AS 'Total Tx  Count (bits)', (AnalyzerPortResults.TotalOctetCount * 8) AS 'Total Rx Count (bits)', GeneratorPortResults.L1BitCount AS 'Tx L1 Count (bits)', AnalyzerPortResults.L1BitCount AS 'Rx L1 Count (bits)', AnalyzerPortResults.MinFrameLength AS 'Rx Min FrameLength', AnalyzerPortResults.MaxFrameLength AS 'Rx Max FrameLength', GeneratorPortResults.TotalCellCount AS 'Total Tx Count (Cells)', AnalyzerPortResults.TotalCellCount AS 'Total Rx Count (Cells)' FROM Port, GeneratorPortResults, Generator, AnalyzerPortResults, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  )", \
                                                     UseCustomSqlString="TRUE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 39")

        RealTimeResultGroupDefinition_3 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Errors", \
                                                     GroupId="object://customgroup/e26c15e5-fb73-46ad-a76b-45304a4e6303/Errors", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="TotalFrameCount TotalFrameCount FcsErrorFrameCount GeneratorCrcErrorFrameCount GeneratorL3ChecksumErrorCount GeneratorL4ChecksumErrorCount Ipv4ChecksumErrorCount TcpChecksumErrorCount UdpChecksumErrorCount PrbsFillOctetCount PrbsBitErrorCount PrbsBitErrorRatio PrbsErrorFrameCount FcsErrorFrameRate GeneratorCrcErrorFrameRate GeneratorL3ChecksumErrorRate GeneratorL4ChecksumErrorRate Ipv4ChecksumErrorRate TcpChecksumErrorRate UdpChecksumErrorRate PrbsBitErrorRate PrbsErrorFrameRate OutSeqFrameCount", \
                                                     CountQuery="", \
                                                     SqlString=" SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', AnalyzerPortResults.FcsErrorFrameCount AS 'Rx FCS Error Count (Frames)', GeneratorPortResults.GeneratorCrcErrorFrameCount AS 'Generator CRC Error Count (Frames)', GeneratorPortResults.GeneratorL3ChecksumErrorCount AS 'Generator L3 Checksum Error Count', GeneratorPortResults.GeneratorL4ChecksumErrorCount AS 'Generator L4 Checksum Error Count', AnalyzerPortResults.Ipv4ChecksumErrorCount AS 'Rx IPv4 Checksum Error Count', AnalyzerPortResults.TcpChecksumErrorCount AS 'Rx TCP Checksum Error Count', AnalyzerPortResults.UdpChecksumErrorCount AS 'Rx UDP Checksum Error Count', AnalyzerPortResults.PrbsFillOctetCount AS 'Rx PRBS Fill Octet Count', AnalyzerPortResults.PrbsBitErrorCount AS 'Rx PRBS Bit Error Count', coalesce(round(cast(AnalyzerPortResults.PrbsBitErrorCount as double)/cast((AnalyzerPortResults.PrbsFillOctetCount * 8) as double), 3), 0.0) as 'PRBS Bit Error Ratio', AnalyzerPortResults.PrbsErrorFrameCount AS 'Rx PRBS Error Frame Count' FROM Port, GeneratorPortResults, Generator, AnalyzerPortResults, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  )", \
                                                     UseCustomSqlString="TRUE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 39")

        RealTimeResultGroupDefinition_4 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Triggers", \
                                                     GroupId="object://customgroup/ddcfebff-9e2d-49e4-8d4a-1cde4792f3c1/Triggers", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="TotalFrameCount TotalFrameCount Trigger1Count Trigger2Count Trigger3Count Trigger4Count Trigger5Count Trigger6Count Trigger7Count Trigger8Count ComboTriggerCount Trigger1Rate Trigger2Rate Trigger3Rate Trigger4Rate Trigger5Rate Trigger6Rate Trigger7Rate Trigger8Rate ComboTriggerRate", \
                                                     CountQuery="", \
                                                     SqlString="SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', AnalyzerPortResults.Trigger1Count AS 'Trigger 1', AnalyzerPortResults.Trigger2Count AS 'Trigger 2', AnalyzerPortResults.Trigger3Count AS 'Trigger 3', AnalyzerPortResults.Trigger4Count AS 'Trigger 4', AnalyzerPortResults.Trigger5Count AS 'Trigger 5', AnalyzerPortResults.Trigger6Count AS 'Trigger 6', AnalyzerPortResults.Trigger7Count AS 'Trigger 7', AnalyzerPortResults.Trigger8Count AS 'Trigger 8', AnalyzerPortResults.ComboTriggerCount AS 'ComboTrigger', AnalyzerPortResults.Trigger1Rate AS 'Trigger 1 Rate', AnalyzerPortResults.Trigger2Rate AS 'Trigger 2 Rate', AnalyzerPortResults.Trigger3Rate AS 'Trigger 3 Rate', AnalyzerPortResults.Trigger4Rate AS 'Trigger 4 Rate', AnalyzerPortResults.Trigger5Rate AS 'Trigger 5 Rate', AnalyzerPortResults.Trigger6Rate AS 'Trigger 6 Rate', AnalyzerPortResults.Trigger7Rate AS 'Trigger 7 Rate', AnalyzerPortResults.Trigger8Rate AS 'Trigger 8 Rate', AnalyzerPortResults.ComboTriggerRate AS 'ComboTrigger Rate' FROM Port, GeneratorPortResults, AnalyzerPortResults, Generator, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) UNION SELECT ExternalDevicePort.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', AnalyzerPortResults.Trigger1Count AS 'Trigger 1', AnalyzerPortResults.Trigger2Count AS 'Trigger 2', AnalyzerPortResults.Trigger3Count AS 'Trigger 3', AnalyzerPortResults.Trigger4Count AS 'Trigger 4', AnalyzerPortResults.Trigger5Count AS 'Trigger 5', AnalyzerPortResults.Trigger6Count AS 'Trigger 6', AnalyzerPortResults.Trigger7Count AS 'Trigger 7', AnalyzerPortResults.Trigger8Count AS 'Trigger 8', AnalyzerPortResults.ComboTriggerCount AS 'ComboTrigger', AnalyzerPortResults.Trigger1Rate AS 'Trigger 1 Rate', AnalyzerPortResults.Trigger2Rate AS 'Trigger 2 Rate', AnalyzerPortResults.Trigger3Rate AS 'Trigger 3 Rate', AnalyzerPortResults.Trigger4Rate AS 'Trigger 4 Rate', AnalyzerPortResults.Trigger5Rate AS 'Trigger 5 Rate', AnalyzerPortResults.Trigger6Rate AS 'Trigger 6 Rate', AnalyzerPortResults.Trigger7Rate AS 'Trigger 7 Rate', AnalyzerPortResults.Trigger8Rate AS 'Trigger 8 Rate', AnalyzerPortResults.ComboTriggerRate AS 'ComboTrigger Rate' FROM ExternalDevicePort, GeneratorPortResults, AnalyzerPortResults, Port, Generator, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND ExternalDevicePort.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) ", \
                                                     UseCustomSqlString="FALSE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 40")

        RealTimeResultGroupDefinition_5 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Protocols", \
                                                     GroupId="object://customgroup/3e090a0e-d3c7-413f-ad01-ccb4a21de519/Protocols", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="TotalFrameCount TotalFrameCount TotalIpv4FrameCount TotalIpv6FrameCount TotalMplsFrameCount GeneratorIpv4FrameCount GeneratorIpv6FrameCount GeneratorVlanFrameCount GeneratorMplsFrameCount Ipv4FrameCount Ipv6FrameCount TcpFrameCount UdpFrameCount MplsFrameCount IcmpFrameCount VlanFrameCount FcoeFrameCount TotalIpv4FrameRate TotalIpv6FrameRate TotalMplsFrameRate GeneratorIpv4FrameRate GeneratorIpv6FrameRate GeneratorVlanFrameRate GeneratorMplsFrameRate Ipv4FrameRate Ipv6FrameRate TcpFrameRate UdpFrameRate MplsFrameRate IcmpFrameRate VlanFrameRate FcoeFrameRate", \
                                                     CountQuery="", \
                                                     SqlString=" SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Frame Count', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Frame Count', GeneratorPortResults.TotalIpv4FrameCount AS 'Total Tx IPv4 Frame', GeneratorPortResults.TotalIpv6FrameCount AS 'Total Tx IPv6 Frame', GeneratorPortResults.TotalMplsFrameCount AS 'Total Tx MPLS Frame', GeneratorPortResults.GeneratorIpv4FrameCount AS 'Generator IPv4 Frame Count', GeneratorPortResults.GeneratorIpv6FrameCount AS 'Generator IPv6 Frame Count', GeneratorPortResults.GeneratorVlanFrameCount AS 'Generator VLAN Frame Count', GeneratorPortResults.GeneratorMplsFrameCount AS 'Generator MPLS Frame Count', AnalyzerPortResults.Ipv4FrameCount AS 'Rx IPv4 Frame Count', AnalyzerPortResults.Ipv6FrameCount AS 'Rx IPv6 Frame Count', AnalyzerPortResults.TcpFrameCount AS 'Rx TCP Frame Count', AnalyzerPortResults.UdpFrameCount AS 'Rx UDP Frame Count', AnalyzerPortResults.MplsFrameCount AS 'Rx MPLS Frame Count', AnalyzerPortResults.IcmpFrameCount AS 'Rx ICMP Frame Count', AnalyzerPortResults.VlanFrameCount AS 'Rx VLAN Frame Count', AnalyzerPortResults.FcoeFrameCount AS 'Rx FCoE Frame Count' FROM Port, GeneratorPortResults, Generator, AnalyzerPortResults, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  )", \
                                                     UseCustomSqlString="TRUE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 41")

        RealTimeResultColumnDefinition_78 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="TotalMplsFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="90", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 88")

        RealTimeResultColumnDefinition_79 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorIpv4FrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="115", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 89")

        RealTimeResultColumnDefinition_80 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorIpv6FrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="117", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 90")

        RealTimeResultColumnDefinition_81 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorVlanFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="127", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 91")

        RealTimeResultColumnDefinition_82 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorMplsFrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="125", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 92")

        RealTimeResultColumnDefinition_83 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv4FrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="114", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 93")

        RealTimeResultColumnDefinition_84 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="Ipv6FrameRate", \
                                                       ColumnDescription="DescribeMe", \
                                                       ColumnWidth="109", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 94")

        RealTimeResultColumnDefinition_85 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="TcpFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="77", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 95")

        RealTimeResultColumnDefinition_86 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="UdpFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="84", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 96")

        RealTimeResultColumnDefinition_87 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="MplsFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="86", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 97")

        RealTimeResultColumnDefinition_88 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="IcmpFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="79", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 98")

        RealTimeResultColumnDefinition_89 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="VlanFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="113", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 99")

        RealTimeResultGroupDefinition_6 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Undersize/Oversize/Jumbo", \
                                                     GroupId="object://customgroup/06ce5837-a7ee-427b-96e8-10cca3ff961a/Undersize/Oversize/Jumbo", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="TotalFrameCount TotalFrameCount GeneratorUndersizeFrameCount UndersizeFrameCount GeneratorOversizeFrameCount OversizeFrameCount GeneratorJumboFrameCount JumboFrameCount PauseFrameCount GeneratorUndersizeFrameRate UndersizeFrameRate GeneratorOversizeFrameRate OversizeFrameRate GeneratorJumboFrameRate JumboFrameRate PauseFrameRate", \
                                                     CountQuery="", \
                                                     SqlString="SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', GeneratorPortResults.GeneratorUndersizeFrameCount AS 'Generator Undersize Count (Frames)', AnalyzerPortResults.UndersizeFrameCount AS 'Rx Undersize Frame Count (Frames)', GeneratorPortResults.GeneratorOversizeFrameCount AS 'Generator Oversize Count (Frames)', AnalyzerPortResults.OversizeFrameCount AS 'Rx Oversize Frame Count (Frames)', GeneratorPortResults.GeneratorJumboFrameCount AS 'Generator Jumbo Count (Frames)', AnalyzerPortResults.JumboFrameCount AS 'Rx Jumbo Frame Count (Frames)', AnalyzerPortResults.PauseFrameCount AS 'Rx Pause Frame Count (Frames)', GeneratorPortResults.GeneratorUndersizeFrameRate AS 'Generator Undersize Rate (fps)', AnalyzerPortResults.UndersizeFrameRate AS 'Rx Undersize Rate (fps)', GeneratorPortResults.GeneratorOversizeFrameRate AS 'Generator Oversize Rate (fps)', AnalyzerPortResults.OversizeFrameRate AS 'Rx Oversize Rate (fps)', GeneratorPortResults.GeneratorJumboFrameRate AS 'Generator Jumbo Frame Rate (fps)', AnalyzerPortResults.JumboFrameRate AS 'Rx Jumbo Rate (fps)', AnalyzerPortResults.PauseFrameRate AS 'Rx Pause Rate (fps)' FROM Port, GeneratorPortResults, AnalyzerPortResults, Generator, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) UNION SELECT ExternalDevicePort.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', GeneratorPortResults.GeneratorUndersizeFrameCount AS 'Generator Undersize Count (Frames)', AnalyzerPortResults.UndersizeFrameCount AS 'Rx Undersize Frame Count (Frames)', GeneratorPortResults.GeneratorOversizeFrameCount AS 'Generator Oversize Count (Frames)', AnalyzerPortResults.OversizeFrameCount AS 'Rx Oversize Frame Count (Frames)', GeneratorPortResults.GeneratorJumboFrameCount AS 'Generator Jumbo Count (Frames)', AnalyzerPortResults.JumboFrameCount AS 'Rx Jumbo Frame Count (Frames)', AnalyzerPortResults.PauseFrameCount AS 'Rx Pause Frame Count (Frames)', GeneratorPortResults.GeneratorUndersizeFrameRate AS 'Generator Undersize Rate (fps)', AnalyzerPortResults.UndersizeFrameRate AS 'Rx Undersize Rate (fps)', GeneratorPortResults.GeneratorOversizeFrameRate AS 'Generator Oversize Rate (fps)', AnalyzerPortResults.OversizeFrameRate AS 'Rx Oversize Rate (fps)', GeneratorPortResults.GeneratorJumboFrameRate AS 'Generator Jumbo Frame Rate (fps)', AnalyzerPortResults.JumboFrameRate AS 'Rx Jumbo Rate (fps)', AnalyzerPortResults.PauseFrameRate AS 'Rx Pause Rate (fps)' FROM ExternalDevicePort, GeneratorPortResults, AnalyzerPortResults, Port, Generator, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND ExternalDevicePort.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) ", \
                                                     UseCustomSqlString="FALSE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 8")

        RealTimeResultColumnDefinition_90 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PfcFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="93", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 100")

        RealTimeResultColumnDefinition_91 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="FcoeFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="93", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 101")

        RealTimeResultColumnDefinition_92 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorUndersizeFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="200", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 102")

        RealTimeResultColumnDefinition_93 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="UndersizeFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="198", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 103")

        RealTimeResultColumnDefinition_94 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorOversizeFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="194", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 104")

        RealTimeResultColumnDefinition_95 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="OversizeFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="192", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 613")

        RealTimeResultColumnDefinition_96 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorJumboFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="185", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 614")

        RealTimeResultColumnDefinition_97 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="JumboFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="182", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 615")

        RealTimeResultColumnDefinition_98 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="AnalyzerPortResults", \
                                                       ColumnPropertyName="PauseFrameCount", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="179", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 616")

        RealTimeResultColumnDefinition_99 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                       ColumnClassName="GeneratorPortResults", \
                                                       ColumnPropertyName="GeneratorUndersizeFrameRate", \
                                                       ColumnDescription="", \
                                                       ColumnWidth="172", \
                                                       ColumnUnits="0", \
                                                       ColumnPrecision="2", \
                                                       ColumnSortType="NONE", \
                                                       Active="TRUE", \
                                                       LocalActive="TRUE", \
                                                       Name="RealTimeResultColumnDefinition 617")

        RealTimeResultColumnDefinition_100 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UndersizeFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 618")

        RealTimeResultColumnDefinition_101 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="GeneratorOversizeFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="166", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 619")

        RealTimeResultColumnDefinition_102 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="OversizeFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="129", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 127")

        RealTimeResultColumnDefinition_103 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="GeneratorJumboFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="191", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 128")

        RealTimeResultColumnDefinition_104 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="JumboFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="119", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 129")

        RealTimeResultColumnDefinition_105 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PauseFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="89", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 130")

        RealTimeResultColumnDefinition_106 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="96", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 131")

        RealTimeResultColumnDefinition_107 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri0FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 132")

        RealTimeResultColumnDefinition_108 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri1FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 133")

        RealTimeResultColumnDefinition_109 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri2FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 134")

        RealTimeResultColumnDefinition_110 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri3FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 135")

        RealTimeResultColumnDefinition_111 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri4FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 136")

        RealTimeResultColumnDefinition_112 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri5FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 137")

        RealTimeResultColumnDefinition_113 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri6FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 138")

        RealTimeResultColumnDefinition_114 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="GeneratorPortResults", \
                                                        ColumnPropertyName="PfcPri7FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="108", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 139")

        RealTimeResultColumnDefinition_115 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri0FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 140")

        RealTimeResultColumnDefinition_116 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri1FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 141")

        RealTimeResultColumnDefinition_117 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri2FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 142")

        RealTimeResultColumnDefinition_118 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri3FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 143")

        RealTimeResultColumnDefinition_119 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri4FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 144")

        RealTimeResultColumnDefinition_120 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri5FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 145")

        RealTimeResultColumnDefinition_121 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri6FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 146")

        RealTimeResultColumnDefinition_122 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PfcPri7FrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultGroupDefinition_7 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="PFC Counters", \
                                                     GroupId="object://customgroup/ce2848b9-5f04-419d-8809-030032c630e4/PFC Counters", \
                                                     ColumnClassName="GeneratorPortResults AnalyzerPortResults AnalyzerPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults GeneratorPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="PfcFrameCount PfcFrameCount PfcFrameRate PfcPri0FrameCount PfcPri1FrameCount PfcPri2FrameCount PfcPri3FrameCount PfcPri4FrameCount PfcPri5FrameCount PfcPri6FrameCount PfcPri7FrameCount PfcPri0FrameCount PfcPri1FrameCount PfcPri2FrameCount PfcPri3FrameCount PfcPri4FrameCount PfcPri5FrameCount PfcPri6FrameCount PfcPri7FrameCount", \
                                                     CountQuery="", \
                                                     SqlString="SELECT Port.Name AS 'Port Name', GeneratorPortResults.PfcFrameCount AS 'Tx PFC Count (Frames)', AnalyzerPortResults.PfcFrameCount AS 'Rx PFC Count (Frames)', GeneratorPortResults.PfcPri0FrameCount AS 'Tx PFC Priority0 Count (Frames)', GeneratorPortResults.PfcPri1FrameCount AS 'Tx PFC Priority1 Count (Frames)', GeneratorPortResults.PfcPri2FrameCount AS 'Tx PFC Priority2 Count (Frames)', GeneratorPortResults.PfcPri3FrameCount AS 'Tx PFC Priority3 Count (Frames)', GeneratorPortResults.PfcPri4FrameCount AS 'Tx PFC Priority4 Count (Frames)', GeneratorPortResults.PfcPri5FrameCount AS 'Tx PFC Priority5 Count (Frames)', GeneratorPortResults.PfcPri6FrameCount AS 'Tx PFC Priority6 Count (Frames)', GeneratorPortResults.PfcPri7FrameCount AS 'Tx PFC Priority7 Count (Frames)', AnalyzerPortResults.PfcPri0FrameCount AS 'Rx PFC Priority0 Count (Frames)', AnalyzerPortResults.PfcPri1FrameCount AS 'Rx PFC Priority1 Count (Frames)', AnalyzerPortResults.PfcPri2FrameCount AS 'Rx PFC Priority2 Count (Frames)', AnalyzerPortResults.PfcPri3FrameCount AS 'Rx PFC Priority3 Count (Frames)', AnalyzerPortResults.PfcPri4FrameCount AS 'Rx PFC Priority4 Count (Frames)', AnalyzerPortResults.PfcPri5FrameCount AS 'Rx PFC Priority5 Count (Frames)', AnalyzerPortResults.PfcPri6FrameCount AS 'Rx PFC Priority6 Count (Frames)', AnalyzerPortResults.PfcPri7FrameCount AS 'Rx PFC Priority7 Count (Frames)', AnalyzerPortResults.PfcPri0Quanta AS 'Rx PFC Priority0 Quanta', AnalyzerPortResults.PfcPri1Quanta AS 'Rx PFC Priority1 Quanta', AnalyzerPortResults.PfcPri2Quanta AS 'Rx PFC Priority2 Quanta', AnalyzerPortResults.PfcPri3Quanta AS 'Rx PFC Priority3 Quanta', AnalyzerPortResults.PfcPri4Quanta AS 'Rx PFC Priority4 Quanta', AnalyzerPortResults.PfcPri5Quanta AS 'Rx PFC Priority5 Quanta', AnalyzerPortResults.PfcPri6Quanta AS 'Rx PFC Priority6 Quanta', AnalyzerPortResults.PfcPri7Quanta AS 'Rx PFC Priority7 Quanta' FROM Port, GeneratorPortResults, AnalyzerPortResults, Generator, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  )", \
                                                     UseCustomSqlString="TRUE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 9")

        RealTimeResultColumnDefinition_123 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PrbsErrorFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_124 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="OutSeqFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_125 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PrbsErrorFrameRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_126 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount1", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_127 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate1", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_128 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount2", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_129 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate2", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="109", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_130 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount3", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_131 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate3", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_132 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount4", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_133 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate4", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_134 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount5", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_135 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate5", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_136 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameCount6", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_137 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UserDefinedFrameRate6", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="135", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultGroupDefinition_8 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="User Defined", \
                                                     GroupId="object://customgroup/45684926-5012-4d7b-a560-70e552840cbb/User Defined", \
                                                     ColumnClassName="AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="UserDefinedFrameCount1 UserDefinedFrameRate1 UserDefinedFrameCount2 UserDefinedFrameRate2 UserDefinedFrameCount3 UserDefinedFrameRate3 UserDefinedFrameCount4 UserDefinedFrameRate4 UserDefinedFrameCount5 UserDefinedFrameRate5 UserDefinedFrameCount6 UserDefinedFrameRate6", \
                                                     CountQuery="", \
                                                     SqlString="SELECT Port.Name AS 'Port Name', GeneratorPortResults.TotalFrameCount AS 'Total Tx Count (Frames)', AnalyzerPortResults.TotalFrameCount AS 'Total Rx Count (Frames)', AnalyzerPortResults.UserDefinedFrameCount1 AS 'User Defined Capture Frame Count 1 (Frames)', AnalyzerPortResults.UserDefinedFrameCount2 AS 'User Defined Capture Frame Count 2 (Frames)', AnalyzerPortResults.UserDefinedFrameCount3 AS 'User Defined Capture Frame Count 3 (Frames)', AnalyzerPortResults.UserDefinedFrameCount4 AS 'User Defined Capture Frame Count 4 (Frames)', AnalyzerPortResults.UserDefinedFrameCount5 AS 'User Defined Capture Frame Count 5 (Frames)', AnalyzerPortResults.UserDefinedFrameCount6 AS 'User Defined Capture Frame Count 6 (Frames)'  FROM Port, GeneratorPortResults, Generator, AnalyzerPortResults, Analyzer WHERE ( Generator.ParentHnd = Port.Handle AND Analyzer.ParentHnd = Port.Handle AND GeneratorPortResults.ParentHnd = Generator.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND GeneratorPortResults.DataSetId = @DataSetId AND Generator.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  )", \
                                                     UseCustomSqlString="TRUE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 14")

        RealTimeResultColumnDefinition_138 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="InOrderFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="16", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 140")

        RealTimeResultColumnDefinition_139 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="ReorderedFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="16", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 141")

        RealTimeResultColumnDefinition_140 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="DroppedFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="16", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 139")

        RealTimeResultColumnDefinition_141 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="DuplicateFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="16", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 142")

        RealTimeResultColumnDefinition_142 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="LateFrameCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="16", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 143")

        RealTimeResultGroupDefinition_9 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                     GroupName="Advanced Sequencing", \
                                                     GroupId="object://customgroup/d775c482-4220-4044-b3d8-d0980146f9dc/Advanced Sequencing", \
                                                     ColumnClassName="AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                     ColumnPropertyName="DroppedFrameCount InOrderFrameCount ReorderedFrameCount DuplicateFrameCount LateFrameCount", \
                                                     CountQuery="", \
                                                     SqlString="SELECT Port.Name AS 'Port Name', AnalyzerPortResults.DroppedFrameCount AS 'Dropped Count (Frames)', AnalyzerPortResults.InOrderFrameCount AS 'In-order Count (Frames)', AnalyzerPortResults.ReorderedFrameCount AS 'Reordered Count (Frames)', AnalyzerPortResults.DuplicateFrameCount AS 'Duplicate Count (Frames)', AnalyzerPortResults.LateFrameCount AS 'Late Count (Frames)' FROM Port, AnalyzerPortResults, Analyzer WHERE ( Analyzer.ParentHnd = Port.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) UNION SELECT ExternalDevicePort.Name AS 'Port Name', AnalyzerPortResults.DroppedFrameCount AS 'Dropped Count (Frames)', AnalyzerPortResults.InOrderFrameCount AS 'In-order Count (Frames)', AnalyzerPortResults.ReorderedFrameCount AS 'Reordered Count (Frames)', AnalyzerPortResults.DuplicateFrameCount AS 'Duplicate Count (Frames)', AnalyzerPortResults.LateFrameCount AS 'Late Count (Frames)' FROM ExternalDevicePort, AnalyzerPortResults, Port, Analyzer WHERE ( Analyzer.ParentHnd = Port.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND ExternalDevicePort.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) ", \
                                                     UseCustomSqlString="FALSE", \
                                                     Active="TRUE", \
                                                     LocalActive="TRUE", \
                                                     Name="RealTimeResultGroupDefinition 9")

        RealTimeResultColumnDefinition_143 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="CorrectedRsFecErrorCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="28", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 144")

        RealTimeResultColumnDefinition_144 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UncorrectedRsFecErrorCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="28", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 145")

        RealTimeResultColumnDefinition_145 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="CorrectedRsFecSymbols", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="1", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 146")

        RealTimeResultColumnDefinition_146 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="CorrectedBaseRFecErrorCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="28", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 147")

        RealTimeResultColumnDefinition_147 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="UncorrectedBaseRFecErrorCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="28", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 148")

        RealTimeResultColumnDefinition_148 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PreRsFecSerRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="29", \
                                                        ColumnPrecision="10", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 149")

        RealTimeResultColumnDefinition_149 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PostRsFecSerRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="29", \
                                                        ColumnPrecision="10", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 150")

        RealTimeResultColumnDefinition_150 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PreBaseRFecSerRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="29", \
                                                        ColumnPrecision="10", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 151")

        RealTimeResultColumnDefinition_151 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_1, \
                                                        ColumnClassName="AnalyzerPortResults", \
                                                        ColumnPropertyName="PostBaseRFecSerRate", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="29", \
                                                        ColumnPrecision="10", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 152")

        RealTimeResultGroupDefinition_10 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_1, \
                                                      GroupName="FEC Counters", \
                                                      GroupId="object://customgroup/bdefbcbd-7034-44a1-9d63-b5a6b6736efb/FEC Counters", \
                                                      ColumnClassName="AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults AnalyzerPortResults", \
                                                      ColumnPropertyName="CorrectedRsFecErrorCount UncorrectedRsFecErrorCount CorrectedRsFecSymbols CorrectedBaseRFecErrorCount UncorrectedBaseRFecErrorCount PreRsFecSerRate PostRsFecSerRate PreBaseRFecSerRate PostBaseRFecSerRate", \
                                                      CountQuery="", \
                                                      SqlString="SELECT Port.Name AS 'Port Name', AnalyzerPortResults.CorrectedRsFecErrorCount AS 'Corrected RS FEC Errors Count (codewords)', AnalyzerPortResults.UncorrectedRsFecErrorCount AS 'Uncorrected RS FEC Errors Count (codewords)', AnalyzerPortResults.CorrectedRsFecSymbols AS 'Corrected RS FEC Symbols', AnalyzerPortResults.CorrectedBaseRFecErrorCount AS 'Corrected BaseR FEC Errors Count (codewords)', AnalyzerPortResults.UncorrectedBaseRFecErrorCount AS 'Uncorrected BaseR FEC Errors Count (codewords)', AnalyzerPortResults.PreRsFecSerRate AS 'Pre RS FEC Error Rate (cwps)', AnalyzerPortResults.PostRsFecSerRate AS 'Post RS FEC Error Rate (cwps)', AnalyzerPortResults.PreBaseRFecSerRate AS 'Pre Base-R FEC Error Rate (cwps)', AnalyzerPortResults.PostBaseRFecSerRate AS 'Post Base-R FEC Error Rate (cwps)' FROM Port, AnalyzerPortResults, Analyzer WHERE ( Analyzer.ParentHnd = Port.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND Port.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) UNION SELECT ExternalDevicePort.Name AS 'Port Name', AnalyzerPortResults.CorrectedRsFecErrorCount AS 'Corrected RS FEC Errors Count (codewords)', AnalyzerPortResults.UncorrectedRsFecErrorCount AS 'Uncorrected RS FEC Errors Count (codewords)', AnalyzerPortResults.CorrectedRsFecSymbols AS 'Corrected RS FEC Symbols', AnalyzerPortResults.CorrectedBaseRFecErrorCount AS 'Corrected BaseR FEC Errors Count (codewords)', AnalyzerPortResults.UncorrectedBaseRFecErrorCount AS 'Uncorrected BaseR FEC Errors Count (codewords)', AnalyzerPortResults.PreRsFecSerRate AS 'Pre RS FEC Error Rate (cwps)', AnalyzerPortResults.PostRsFecSerRate AS 'Post RS FEC Error Rate (cwps)', AnalyzerPortResults.PreBaseRFecSerRate AS 'Pre Base-R FEC Error Rate (cwps)', AnalyzerPortResults.PostBaseRFecSerRate AS 'Post Base-R FEC Error Rate (cwps)' FROM ExternalDevicePort, AnalyzerPortResults, Port, Analyzer WHERE ( Analyzer.ParentHnd = Port.Handle AND AnalyzerPortResults.ParentHnd = Analyzer.Handle AND ExternalDevicePort.DataSetId = @DataSetId AND AnalyzerPortResults.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId AND Analyzer.DataSetId = @DataSetId  ) ", \
                                                      UseCustomSqlString="FALSE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultGroupDefinition 10")

        Perspective_1 = stc.create("Perspective", under=Project_1, \
                                   PerspectiveViewOwner="USER", \
                                   Active="TRUE", \
                                   LocalActive="TRUE", \
                                   Name="Perspective 1")

        PerspectiveNode_1 = stc.create("PerspectiveNode", under=Perspective_1, \
                                       Guid="8CF0ABC3-9F7C-46bd-A22E-00D88A8376D3", \
                                       Data="<NodeData Name=\"resultFrame.1\" FrameId=\"8CF0ABC3-9F7C-46bd-A22E-00D88A8376D3\" Active=\"false\" RowCount=\"1\" ColumnCount=\"2\" />", \
                                       ContentData="""<ContentData><NodeContentData FrameName=\"frame://core/Port/ResultQuery:(1, 0, 0)\" ResultDataSetId=\"Port Traffic\\Basic Traffic Results\" Column=\"0\" Row=\"0\" DockPanelNumber=\"1\" /><NodeContentData FrameName=\"frame://core/DynamicResultView/ResultQuery:(1, 0, 1)\" ResultDataSetId=\"Port Traffic and Counters\\Aggregate Port L1 Tx Rate\" Column=\"1\" Row=\"0\" DockPanelNumber=\"1\" /></ContentData>

            """, \
                                       Active="TRUE", \
                                       LocalActive="TRUE", \
                                       Name="PerspectiveNode 5")

        PerspectiveNode_2 = stc.create("PerspectiveNode", under=Perspective_1, \
                                       Guid="1F412EE6-760C-4937-9644-ACFA463EA44E", \
                                       Data="<NodeData Name=\"resultFrame.2\" FrameId=\"1F412EE6-760C-4937-9644-ACFA463EA44E\" Active=\"true\" RowCount=\"1\" ColumnCount=\"2\" />", \
                                       ContentData="""<ContentData><NodeContentData FrameName=\"frame://core/EmulatedDevice/ResultQuery:(2, 0, 0)\" ResultDataSetId=\"Router Protocols\\BGP Results\" Column=\"0\" Row=\"0\" DockPanelNumber=\"2\" /></ContentData>

            """, \
                                       Active="TRUE", \
                                       LocalActive="TRUE", \
                                       Name="PerspectiveNode 6")

        DynamicResultView_1 = stc.create("DynamicResultView", under=Project_1, \
                                         ResultSourceClass="Port", \
                                         SaveToConfig="TRUE", \
                                         Identifier="Port Traffic and Counters\\Aggregate Port L1 Tx Rate", \
                                         Persistent="TRUE", \
                                         CreatorId="", \
                                         IsDeprecated="FALSE", \
                                         Path="Port Traffic", \
                                         ResultViewOwner="SYSTEM", \
                                         Description="object://core/DynamicResultView", \
                                         CustomDisplayName="", \
                                         CustomDisplayPath="Port Traffic and Counters", \
                                         Active="TRUE", \
                                         LocalActive="TRUE", \
                                         Name="Aggregate Port L1 Tx Rate")

        PresentationResultQuery_1 = stc.create("PresentationResultQuery", under=DynamicResultView_1, \
                                               SelectProperties="Port.TxL1BitRate Port.TxMaxLineRate Project.Name", \
                                               WhereConditions="", \
                                               GroupByProperties="Project.Name", \
                                               LimitOffset="0", \
                                               LimitSize="2000", \
                                               SortBy="", \
                                               ArchivingOption="NONE", \
                                               ResultState="AVAILABLE", \
                                               ArchivingInterval="10", \
                                               DatabaseFileName="", \
                                               DisableAutoGrouping="FALSE", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="PresentationResultQuery 1")

        ColumnDisplayProperties_1 = stc.create("ColumnDisplayProperties", under=DynamicResultView_1, \
                                               ColumnPropertyId="Port.TxL1BitRate", \
                                               ColumnCaption="Tx L1 Rate", \
                                               ColumnWidth="0", \
                                               ColumnUnits="5", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 1")

        ColumnDisplayProperties_2 = stc.create("ColumnDisplayProperties", under=DynamicResultView_1, \
                                               ColumnPropertyId="Port.TxMaxLineRate", \
                                               ColumnCaption="Tx Max Line Rate", \
                                               ColumnWidth="0", \
                                               ColumnUnits="5", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 2")

        ColumnDisplayProperties_3 = stc.create("ColumnDisplayProperties", under=DynamicResultView_1, \
                                               ColumnPropertyId="Project.Name", \
                                               ColumnCaption="Project Name", \
                                               ColumnWidth="0", \
                                               ColumnUnits="5", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 3")

        Host_1 = (stc.get(Port_1, 'children-Host')).split(' ')[0]
        stc.config(Host_1, \
                   DeviceCount="1", \
                   EnablePingResponse="FALSE", \
                   RouterId=(lab_credentials.get('ip_2971')), \
                   RouterIdStep=(lab_credentials.get('ip_0001')), \
                   Ipv6RouterId=(lab_credentials.get('ip6_0064')), \
                   Ipv6RouterIdStep=(lab_credentials.get('ip6_0004')), \
                   ReadOnly="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Host")

        EthIIIf_1 = stc.create("EthIIIf", under=Host_1, \
                               SourceMac=("00:10:94:00:00:02"), \
                               SrcMacStep=("00:00:00:00:00:01"), \
                               SrcMacList="", \
                               SrcMacStepMask=("00:00:ff:ff:ff:ff"), \
                               SrcMacRepeatCount="0", \
                               Authenticator="default", \
                               UseDefaultPhyMac="FALSE", \
                               IfCountPerLowerIf="1", \
                               IfRecycleCount="0", \
                               IsDecorated="FALSE", \
                               IsLoopbackIf="FALSE", \
                               IsRange="TRUE", \
                               IsDirectlyConnected="TRUE", \
                               IsRealism="FALSE", \
                               Active="TRUE", \
                               LocalActive="TRUE", \
                               Name="EthernetII 1")

        HdlcIf_1 = stc.create("HdlcIf", under=Host_1, \
                              ProtocolType="HDLC_PROTOCOL_TYPE_IPV4", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="TRUE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name="HDLC 1")

        PppIf_1 = stc.create("PppIf", under=Host_1, \
                             ProtocolId="PPP_PROTOCOL_ID_IPV4", \
                             IfCountPerLowerIf="1", \
                             IfRecycleCount="0", \
                             IsDecorated="FALSE", \
                             IsLoopbackIf="FALSE", \
                             IsRange="TRUE", \
                             IsDirectlyConnected="TRUE", \
                             IsRealism="FALSE", \
                             Active="TRUE", \
                             LocalActive="TRUE", \
                             Name="PPP 1")

        PppIf_2 = stc.create("PppIf", under=Host_1, \
                             ProtocolId="PPP_PROTOCOL_ID_IPV4", \
                             IfCountPerLowerIf="1", \
                             IfRecycleCount="0", \
                             IsDecorated="FALSE", \
                             IsLoopbackIf="FALSE", \
                             IsRange="TRUE", \
                             IsDirectlyConnected="TRUE", \
                             IsRealism="FALSE", \
                             Active="TRUE", \
                             LocalActive="TRUE", \
                             Name="PPP 2")

        Ipv4If_1 = stc.create("Ipv4If", under=Host_1, \
                              Address=(lab_credentials.get('ip_3003')), \
                              AddrStep=(lab_credentials.get('ip_0001')), \
                              AddrStepMask=(("255.255.255.255")), \
                              SkipReserved="TRUE", \
                              AddrList="", \
                              AddrRepeatCount="0", \
                              AddrResolver="default", \
                              PrefixLength="24", \
                              UsePortDefaultIpv4Gateway="FALSE", \
                              Gateway=(lab_credentials.get('ip_3002')), \
                              GatewayStep=(("0.0.0.0")), \
                              GatewayRepeatCount="0", \
                              GatewayRecycleCount="0", \
                              UseIpAddrRangeSettingsForGateway="FALSE", \
                              GatewayList="", \
                              ResolveGatewayMac="TRUE", \
                              GatewayMac=("00:00:01:00:00:01"), \
                              GatewayMacResolver="default", \
                              Ttl="255", \
                              TosType="TOS", \
                              Tos="192", \
                              NeedsAuthentication="FALSE", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="TRUE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name="IPv4 1")

        Ipv6If_1 = stc.create("Ipv6If", under=Host_1, \
                              Address=(lab_credentials.get('ip6_0065')), \
                              AddrStep=(lab_credentials.get('ip6_0004')), \
                              AddrStepMask=(lab_credentials.get('ip6_0957')), \
                              SkipReserved="FALSE", \
                              AddrList="", \
                              AddrRepeatCount="0", \
                              AddrResolver="default", \
                              AllocateEui64LinkLocalAddress="FALSE", \
                              PrefixLength="64", \
                              UsePortDefaultIpv6Gateway="FALSE", \
                              EnableGatewayLearning="FALSE", \
                              Gateway=("::"), \
                              GatewayStep=("::"), \
                              GatewayRepeatCount="0", \
                              UseIpAddrRangeSettingsForGateway="FALSE", \
                              GatewayList="", \
                              GatewayRecycleCount="0", \
                              ResolveGatewayMac="TRUE", \
                              GatewayMac=("00:00:01:00:00:01"), \
                              GatewayMacResolver="default", \
                              HopLimit="255", \
                              TrafficClass="0", \
                              FlowLabel="7", \
                              NeedsAuthentication="FALSE", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="TRUE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name="IPv6 1")

        Ipv6If_2 = stc.create("Ipv6If", under=Host_1, \
                              Address=(lab_credentials.get('ip6_0065')), \
                              AddrStep=(lab_credentials.get('ip6_0004')), \
                              AddrStepMask=(lab_credentials.get('ip6_0957')), \
                              SkipReserved="FALSE", \
                              AddrList="", \
                              AddrRepeatCount="0", \
                              AddrResolver="default", \
                              AllocateEui64LinkLocalAddress="FALSE", \
                              PrefixLength="64", \
                              UsePortDefaultIpv6Gateway="FALSE", \
                              EnableGatewayLearning="FALSE", \
                              Gateway=("::"), \
                              GatewayStep=("::"), \
                              GatewayRepeatCount="0", \
                              UseIpAddrRangeSettingsForGateway="FALSE", \
                              GatewayList="", \
                              GatewayRecycleCount="0", \
                              ResolveGatewayMac="TRUE", \
                              GatewayMac=("00:00:01:00:00:01"), \
                              GatewayMacResolver="default", \
                              HopLimit="255", \
                              TrafficClass="0", \
                              FlowLabel="7", \
                              NeedsAuthentication="FALSE", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="TRUE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name="IPv6 2")

        SystemResourceManager_1 = (stc.get(Port_1, 'children-SystemResourceManager')).split(' ')[0]
        stc.config(SystemResourceManager_1, \
                   MemoryThreshold="80", \
                   MemoryThresholdEnable="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Resource Manager 1")

        Generator_1 = (stc.get(Port_1, 'children-Generator')).split(' ')[0]
        stc.config(Generator_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Traffic Generator 1")

        GeneratorConfig_1 = (stc.get(Generator_1, 'children-GeneratorConfig')).split(' ')[0]
        stc.config(GeneratorConfig_1, \
                   SchedulingMode="PORT_BASED", \
                   AdvancedInterleaving="FALSE", \
                   Duration="30", \
                   DurationMode="CONTINUOUS", \
                   StepSize="1", \
                   TimestampLatchMode="START_OF_FRAME", \
                   RandomLengthSeed="10900842", \
                   JumboFrameThreshold="1518", \
                   OversizeFrameThreshold="9018", \
                   UndersizeFrameThreshold="64", \
                   BurstSize="1", \
                   LoadUnit="PERCENT_LINE_RATE", \
                   LoadMode="FIXED", \
                   FixedLoad="10", \
                   RandomMaxLoad="100", \
                   RandomMinLoad="10", \
                   InterFrameGap="12", \
                   InterFrameGapUnit="BYTES", \
                   SmoothenRandomLength="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Generator Configuration 1")

        Analyzer_1 = (stc.get(Port_1, 'children-Analyzer')).split(' ')[0]
        stc.config(Analyzer_1, \
                   FilterOnStreamId="TRUE", \
                   FilterOnInnerIP="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Traffic Analyzer 1")

        AnalyzerConfig_1 = (stc.get(Analyzer_1, 'children-AnalyzerConfig')).split(' ')[0]
        stc.config(AnalyzerConfig_1, \
                   TimestampLatchMode="START_OF_FRAME", \
                   SigMode="ENHANCED_DETECTION", \
                   HistogramMode="LATENCY", \
                   JumboFrameThreshold="1518", \
                   OversizeFrameThreshold="9018", \
                   UndersizeFrameThreshold="64", \
                   AdvSeqCheckerLateThreshold="1000", \
                   VlanAlternateTpid="34984", \
                   AlternateSigOffset="0", \
                   LatencyMode="PER_STREAM_RX_LATENCY_ON", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Advanced Analyzer Settings 1")

        InterarrivalTimeHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-InterarrivalTimeHistogram')).split(' ')[0]
        stc.config(InterarrivalTimeHistogram_1, \
                   Description="(ns)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        LatencyHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-LatencyHistogram')).split(' ')[0]
        stc.config(LatencyHistogram_1, \
                   Description="(ns)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        FrameLengthHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-FrameLengthHistogram')).split(' ')[0]
        stc.config(FrameLengthHistogram_1, \
                   Description="(in bytes)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        SeqRunLengthHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-SeqRunLengthHistogram')).split(' ')[0]
        stc.config(SeqRunLengthHistogram_1, \
                   Description="(in frames)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        SeqDiffCheckHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-SeqDiffCheckHistogram')).split(' ')[0]
        stc.config(SeqDiffCheckHistogram_1, \
                   Description="(in deltas)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        JitterHistogram_1 = (stc.get(AnalyzerConfig_1, 'children-JitterHistogram')).split(' ')[0]
        stc.config(JitterHistogram_1, \
                   Description="(ns)", \
                   BucketSizeList="2 4 8 16 32 64 128 256 512 1024 2048 4096 8192 16384 32768 65536", \
                   LimitList="2 6 14 30 62 126 254 510 1022 2046 4094 8190 16382 32766 65534", \
                   DistributionMode="CUSTOM_MODE", \
                   ConfigMode="CONFIG_SIZE_MODE", \
                   DistributionModeSize="1024", \
                   UniformDistributionSize="8", \
                   CenterPoint="568", \
                   BucketSizeUnit="TEN_NANOSECONDS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Histograms 1")

        DiffServConfig_1 = (stc.get(Analyzer_1, 'children-DiffServConfig')).split(' ')[0]
        stc.config(DiffServConfig_1, \
                   QualifyIpv6DstAddr="FALSE", \
                   Ipv6DstAddr=(lab_credentials.get('ip6_0956')), \
                   QualifyIpv4DstAddr="FALSE", \
                   Ipv4DstAddr=(("0.0.0.0")), \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="QoS Settings 1")

        HighResolutionSamplingPortConfig_1 = \
        (stc.get(Analyzer_1, 'children-HighResolutionSamplingPortConfig')).split(' ')[0]
        stc.config(HighResolutionSamplingPortConfig_1, \
                   BaselineSampleCount="3", \
                   EnableTrigger="TRUE", \
                   TriggerCondition="LESS_THAN", \
                   TriggerValueUnitMode="PERCENT_BASELINE", \
                   TriggerStat="TotalFrameRate", \
                   TriggerValue="95", \
                   TriggerLocation="20", \
                   TimingMode="INTERVAL", \
                   SamplingInterval="10", \
                   SamplingDuration="10", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="High Resolution Port Sampling 1")

        Capture_1 = (stc.get(Port_1, 'children-Capture')).split(' ')[0]
        stc.config(Capture_1, \
                   ElapsedTime=("0:00:00"), \
                   TabIndex="0", \
                   Mode="REGULAR_MODE", \
                   SrcMode="TX_RX_MODE", \
                   RealTimeMode="REALTIME_DISABLE", \
                   FlagMode="REGULAR_FLAG_MODE", \
                   BufferMode="WRAP", \
                   Start="16384", \
                   Stop="0", \
                   SliceMode="DISABLE", \
                   SliceOffsetRef="PREAMBLE", \
                   SliceOffset="0", \
                   SliceCaptureSize="128", \
                   RealTimeFramesBuffer="0", \
                   RealTimeBufferStatus="FALSE", \
                   CurrentTask="IDLE", \
                   CurrentFiltersUsed="0", \
                   CurrentFilterBytesUsed="0", \
                   AbortSaveTask="FALSE", \
                   PostStopTriggerBuffer="255", \
                   CaptureFilterMode="FRAMECONTENT", \
                   SaveBufferWithPreamble="FALSE", \
                   IncreasedMemorySupport="FALSE", \
                   Ieee80211FilterString="", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Capture 1")

        CaptureFilter_1 = (stc.get(Capture_1, 'children-CaptureFilter')).split(' ')[0]
        stc.config(CaptureFilter_1, \
                   QualifyEvents="TRUE", \
                   FilterName="", \
                   SigPresent="IGNORE", \
                   Oversized="IGNORE", \
                   Jumbo="IGNORE", \
                   Undersized="IGNORE", \
                   FcsError="IGNORE", \
                   Ipv4CheckSumError="IGNORE", \
                   TcpUdpIgmpCheckSumError="IGNORE", \
                   SigSeqNumError="IGNORE", \
                   Tcp="IGNORE", \
                   Udp="IGNORE", \
                   Ipv4="IGNORE", \
                   Ipv6="IGNORE", \
                   Igmp="IGNORE", \
                   FrameLenMatch="IGNORE", \
                   StreamIdMatch="IGNORE", \
                   PrbsError="IGNORE", \
                   FilterExpression="{ None }", \
                   GuiExpression="", \
                   FrameLength="0", \
                   StreamId="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Qualify Events 1")

        CaptureFilterStartEvent_1 = (stc.get(Capture_1, 'children-CaptureFilterStartEvent')).split(' ')[0]
        stc.config(CaptureFilterStartEvent_1, \
                   StartEvents="FALSE", \
                   FilterName="", \
                   SigPresent="IGNORE", \
                   Oversized="IGNORE", \
                   Jumbo="IGNORE", \
                   Undersized="IGNORE", \
                   FcsError="IGNORE", \
                   Ipv4CheckSumError="IGNORE", \
                   TcpUdpIgmpCheckSumError="IGNORE", \
                   SigSeqNumError="IGNORE", \
                   Tcp="IGNORE", \
                   Udp="IGNORE", \
                   Ipv4="IGNORE", \
                   Ipv6="IGNORE", \
                   Igmp="IGNORE", \
                   FrameLenMatch="IGNORE", \
                   StreamIdMatch="IGNORE", \
                   PrbsError="IGNORE", \
                   FilterExpression="{ None }", \
                   GuiExpression="", \
                   FrameLength="0", \
                   StreamId="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Start Events 1")

        CaptureFilterStopEvent_1 = (stc.get(Capture_1, 'children-CaptureFilterStopEvent')).split(' ')[0]
        stc.config(CaptureFilterStopEvent_1, \
                   StopEvents="FALSE", \
                   FilterName="", \
                   SigPresent="IGNORE", \
                   Oversized="IGNORE", \
                   Jumbo="IGNORE", \
                   Undersized="IGNORE", \
                   FcsError="IGNORE", \
                   Ipv4CheckSumError="IGNORE", \
                   TcpUdpIgmpCheckSumError="IGNORE", \
                   SigSeqNumError="IGNORE", \
                   Tcp="IGNORE", \
                   Udp="IGNORE", \
                   Ipv4="IGNORE", \
                   Ipv6="IGNORE", \
                   Igmp="IGNORE", \
                   FrameLenMatch="IGNORE", \
                   StreamIdMatch="IGNORE", \
                   PrbsError="IGNORE", \
                   FilterExpression="{ None }", \
                   GuiExpression="", \
                   FrameLength="0", \
                   StreamId="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Stop Events 1")

        CaptureIeee80211_1 = (stc.get(Capture_1, 'children-CaptureIeee80211')).split(' ')[0]
        stc.config(CaptureIeee80211_1, \
                   ChannelWidth="CHANNEL_WIDTH_40M", \
                   Channel="36", \
                   SecondChannel="149", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Capture IEEE 802.11 1")

        CaptureRawPacketTagsInfo_1 = (stc.get(Capture_1, 'children-CaptureRawPacketTagsInfo')).split(' ')[0]
        stc.config(CaptureRawPacketTagsInfo_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="CaptureRawPacketTagsInfo 1")

        ArpCache_1 = (stc.get(Port_1, 'children-ArpCache')).split(' ')[0]
        stc.config(ArpCache_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ArpCache 1")

        ArpNdReport_1 = (stc.get(Port_1, 'children-ArpNdReport')).split(' ')[0]
        stc.config(ArpNdReport_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ArpNdReport 1")

        PingReport_1 = (stc.get(Port_1, 'children-PingReport')).split(' ')[0]
        stc.config(PingReport_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PingReport 1")

        IgmpPortConfig_1 = (stc.get(Port_1, 'children-IgmpPortConfig')).split(' ')[0]
        stc.config(IgmpPortConfig_1, \
                   RatePps="0", \
                   MaxBurst="0", \
                   CalculateLatencyDelay="10", \
                   VlanSubFilter="OUTER", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="IgmpPortConfig 1")

        MldPortConfig_1 = (stc.get(Port_1, 'children-MldPortConfig')).split(' ')[0]
        stc.config(MldPortConfig_1, \
                   RatePps="0", \
                   MaxBurst="0", \
                   CalculateLatencyDelay="10", \
                   VlanSubFilter="OUTER", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MldPortConfig 1")

        OsePortConfig_1 = (stc.get(Port_1, 'children-OsePortConfig')).split(' ')[0]
        stc.config(OsePortConfig_1, \
                   VirtualSwitch="OVS_2_1", \
                   ManufacturerDescription="Spirent Communications", \
                   HardwareDescription="Open vSwitch", \
                   SerialNumber="None", \
                   DatapathDescription="None", \
                   ExposeOvsdb="FALSE", \
                   OvsdbPortNumber="6640", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="OsePortConfig 1")

        OvsdbPortConfig_1 = (stc.get(Port_1, 'children-OvsdbPortConfig')).split(' ')[0]
        stc.config(OvsdbPortConfig_1, \
                   ConnectionType="TCP", \
                   PrivateKey="", \
                   Certificate="", \
                   CaCertificates="", \
                   TlsConnectionOpen="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="OVSDB Port Configuration 1")

        OpflexPortConfig_1 = (stc.get(Port_1, 'children-OpflexPortConfig')).split(' ')[0]
        stc.config(OpflexPortConfig_1, \
                   DomainName="Openstack", \
                   AgentName="Agent1", \
                   RenderersIntBridgeName="br-", \
                   AccessBridgeName="br-access", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Opflex Port Configuration 1")

        VxlanPortConfig_1 = (stc.get(Port_1, 'children-VxlanPortConfig')).split(' ')[0]
        stc.config(VxlanPortConfig_1, \
                   UdpDstPort="4789", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="VXLAN Port Configuration 1")

        QbvStreamConfig_1 = (stc.get(Port_1, 'children-QbvStreamConfig')).split(' ')[0]
        stc.config(QbvStreamConfig_1, \
                   ConfigQbvParams="FALSE", \
                   GptpBaseTime="0.0", \
                   GateCycleTime="1000", \
                   StartTimeWithinCycle="0", \
                   TickGranularityOfDut="2.5", \
                   StreamStartWaitTime="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="QbvStreamConfig 1")

        StpPortConfig_1 = (stc.get(Port_1, 'children-StpPortConfig')).split(' ')[0]
        stc.config(StpPortConfig_1, \
                   StpType="STP", \
                   PortType="TRUNK", \
                   EthernetType="8100", \
                   NativeVlan="1", \
                   EnablePt2PtLink="FALSE", \
                   EnableMacAddrReduction="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="StpPortConfig 1")

        Dhcpv4PortConfig_1 = (stc.get(Port_1, 'children-Dhcpv4PortConfig')).split(' ')[0]
        stc.config(Dhcpv4PortConfig_1, \
                   MaxMsgSize="576", \
                   LeaseTime="60", \
                   MsgTimeout="60", \
                   RetryCount="4", \
                   RequestRate="100", \
                   ReleaseRate="100", \
                   StartingXid="0", \
                   OutstandingSessionCount="1000", \
                   SeqType="SEQUENTIAL", \
                   MaxDnav4RetryCount="0", \
                   Dnav4Timeout="1000", \
                   EnableAssignCustomOptionsForHosts="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Dhcpv4PortConfig 1")

        Dhcpv6PortConfig_1 = (stc.get(Port_1, 'children-Dhcpv6PortConfig')).split(' ')[0]
        stc.config(Dhcpv6PortConfig_1, \
                   RequestRate="100", \
                   ReleaseRate="100", \
                   RenewRate="100", \
                   SessionAutoRetry="FALSE", \
                   RetryAttempts="0", \
                   NoWaitMultiAdv="FALSE", \
                   EnableBlockRate="FALSE", \
                   SolicitTimeout="1", \
                   MaxSolicitRetryTimeout="120", \
                   SolicitRetryCount="10", \
                   IndefSolicitRetry="FALSE", \
                   DisableSolicitRetry="FALSE", \
                   RequestTimeout="1", \
                   MaxRequestRetryTimeout="30", \
                   RequestRetryCount="10", \
                   IndefRequestRetry="FALSE", \
                   DisableRequestRetry="FALSE", \
                   ConfirmTimeout="1", \
                   MaxConfirmTimeout="4", \
                   MaxConfirmDuration="10", \
                   RenewTimeout="10", \
                   MaxRenewRetryTimeout="600", \
                   RenewRetryCount="0", \
                   IndefRenewRetry="TRUE", \
                   DisableRenewRetry="FALSE", \
                   RebindTimeout="10", \
                   MaxRebindRetryTimeout="600", \
                   RebindRetryCount="0", \
                   IndefRebindRetry="TRUE", \
                   DisableRebindRetry="FALSE", \
                   ReleaseTimeout="1", \
                   ReleaseRetryCount="5", \
                   IndefReleaseRetry="FALSE", \
                   DisableReleaseRetry="FALSE", \
                   DeclineTimeout="1", \
                   DeclineRetryCount="5", \
                   IndefDeclineRetry="FALSE", \
                   DisableDeclineRetry="FALSE", \
                   OutstandingSessionCount="1000", \
                   InfoRequestTimeout="1", \
                   MaxInfoRequestTimeout="120", \
                   InfoRequestRetryCount="0", \
                   IndefInfoRequestRetry="TRUE", \
                   DisableInfoRequestRetry="FALSE", \
                   LeaseTime="86400", \
                   SeqType="SEQUENTIAL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Dhcpv6PortConfig 1")

        SaaPortConfig_1 = (stc.get(Port_1, 'children-SaaPortConfig')).split(' ')[0]
        stc.config(SaaPortConfig_1, \
                   RequestRate="300", \
                   OutstandingSessionCount="1000", \
                   SeqType="PARALLEL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="SaaPortConfig 1")

        L2tpPortConfig_1 = (stc.get(Port_1, 'children-L2tpPortConfig')).split(' ')[0]
        stc.config(L2tpPortConfig_1, \
                   L2tpVersion="L2TPV2", \
                   L2tpNodeType="LAC", \
                   TunnelConnectRate="100", \
                   SeqType="SEQUENTIAL", \
                   ConnectRateV3="100", \
                   DisconnectRateV3="1000", \
                   SessionOutstandingV3="100", \
                   CsurqRate="100", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="L2tpPortConfig 1")

        PppoxPortConfig_1 = (stc.get(Port_1, 'children-PppoxPortConfig')).split(' ')[0]
        stc.config(PppoxPortConfig_1, \
                   EmulationType="CLIENT", \
                   EnableBlockRate="FALSE", \
                   ConnectRate="100", \
                   DisconnectRate="1000", \
                   SessionOutstanding="100", \
                   SeqType="SEQUENTIAL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PppoxPortConfig 1")

        PppProtocolConfig_1 = (stc.get(Port_1, 'children-PppProtocolConfig')).split(' ')[0]
        stc.config(PppProtocolConfig_1, \
                   PapRequestTimeout="3", \
                   MaxPapRequestAttempts="10", \
                   ChapChalRequestTimeout="3", \
                   ChapAckTimeout="3", \
                   MaxChapRequestReplyAttempts="10", \
                   AutoRetryCount="65535", \
                   EnableAutoRetry="FALSE", \
                   EnableSessionAutoRetry="FALSE", \
                   Ipv4PeerAddr=(("0.0.0.0")), \
                   Ipv6PeerAddr=("::"), \
                   IpcpEncap="IPV4", \
                   Protocol="PPPOPOS", \
                   EnableMruNegotiation="TRUE", \
                   EnableMagicNum="TRUE", \
                   EnableNcpTermination="FALSE", \
                   Authentication="NONE", \
                   IncludeTxChapId="TRUE", \
                   EnableOsi="FALSE", \
                   EnableMpls="FALSE", \
                   MruSize="1492", \
                   EnableEchoRequest="FALSE", \
                   EchoRequestGenFreq="10", \
                   MaxEchoRequestAttempts="1", \
                   LcpConfigRequestTimeout="3", \
                   LcpConfigRequestMaxAttempts="10", \
                   LcpTermRequestTimeout="3", \
                   LcpTermRequestMaxAttempts="10", \
                   NcpConfigRequestTimeout="3", \
                   NcpConfigRequestMaxAttempts="10", \
                   MaxNaks="5", \
                   Username="spirent", \
                   Password="spirent", \
                   UseAuthenticationList="FALSE", \
                   AuthenticationFilePath="", \
                   EnablePrimaryDns="TRUE", \
                   PrimaryDns="null", \
                   EnableSecondaryDns="TRUE", \
                   SecondaryDns="null", \
                   RAMOFlag="NODHCP", \
                   ConnectRate="100", \
                   DisconnectRate="100", \
                   UsePartialBlockState="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PPP 1")

        AncpPortConfig_1 = (stc.get(Port_1, 'children-AncpPortConfig')).split(' ')[0]
        stc.config(AncpPortConfig_1, \
                   EstablishRate="100", \
                   TerminateRate="100", \
                   SeqType="SEQUENTIAL", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="AncpPortConfig 1")

        EoamPortConfig_1 = (stc.get(Port_1, 'children-EoamPortConfig')).split(' ')[0]
        stc.config(EoamPortConfig_1, \
                   EtherType="8902", \
                   MulticastMacType1=("01:80:c2:00:00:30"), \
                   MulticastMacType2=("01:80:c2:00:00:38"), \
                   EncodeMeLevel="TRUE", \
                   DisableContChkRx="FALSE", \
                   LinkTraceResponseRelayAction="DEFAULT", \
                   ImmediateLinkTraceResponse="FALSE", \
                   ImmediateLoopbackResponse="FALSE", \
                   EchoTlvsInDelayMeasurementResponse="TRUE", \
                   EchoTlvsInLossMeasurementResponse="TRUE", \
                   EchoTlvsInSlr="TRUE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="EoamPortConfig 1")

        AppPerfPortConfig_1 = (stc.get(Port_1, 'children-AppPerfPortConfig')).split(' ')[0]
        stc.config(AppPerfPortConfig_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="AppPerfPortConfig 1")

        VqAnalyzer_1 = (stc.get(Port_1, 'children-VqAnalyzer')).split(' ')[0]
        stc.config(VqAnalyzer_1, \
                   FrameLossConcealmentRobustness="4", \
                   SlicesPerIframe="0", \
                   NominalDelay="3", \
                   MaxPktCount="65535", \
                   MosVThreshold="1", \
                   MosVNormalizedThreshold="1", \
                   MosAvThreshold="1", \
                   MosAThreshold="1", \
                   PidInterval="1", \
                   PatRepetition="0.5", \
                   PmtRepetition="0.5", \
                   PcrContinuity="0.1", \
                   PcrRepetition="0.04", \
                   PtsRepetition="0.7", \
                   RtpTimestampThreshold="3", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="VqAnalyzer 1")

        EthernetCopper_1 = stc.create("EthernetCopper", under=Port_1, \
                                      AutoMdix="FALSE", \
                                      TestMode="NORMAL_OPERATION", \
                                      PerformanceMode="STC_DEFAULT", \
                                      LineSpeed="SPEED_1G", \
                                      AlternateSpeeds="", \
                                      AdvertiseIEEE="TRUE", \
                                      AdvertiseNBASET="TRUE", \
                                      Enable8023brPerPort="FALSE", \
                                      AutoNegotiation="TRUE", \
                                      AutoNegotiationMasterSlave="MASTER", \
                                      AutoNegotiationMasterSlaveEnable="TRUE", \
                                      DownshiftEnable="FALSE", \
                                      FlowControl="FALSE", \
                                      OptimizedXon="DISABLE", \
                                      PfcCableDelayType="FIBER", \
                                      PfcCableDelay="0", \
                                      Duplex="FULL", \
                                      CollisionExponent="10", \
                                      InternalPpmAdjust="0", \
                                      TransmitClockSource="INTERNAL", \
                                      ManagementRegistersTemplate="Templates/Mii/default_mii.xml", \
                                      IgnoreLinkStatus="FALSE", \
                                      DataPathMode="NORMAL", \
                                      Mtu="1500", \
                                      EnforceMtuOnRx="FALSE", \
                                      PortSetupMode="PORTCONFIG_ONLY", \
                                      ForwardErrorCorrection="TRUE", \
                                      CustomFecChange="0", \
                                      CustomFecMode="KR_FEC", \
                                      IgnoreFirmwareDefault="FALSE", \
                                      Active="TRUE", \
                                      LocalActive="TRUE", \
                                      Name="Ethernet Copper Phy 1")

        Mii_1 = (stc.get(EthernetCopper_1, 'children-Mii')).split(' ')[0]
        stc.config(Mii_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Mii 1")

        MiiRegister_1 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[0]
        stc.config(MiiRegister_1, \
                   Address="0", \
                   RegValue="4416", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Control")

        MiiRegister_2 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[1]
        stc.config(MiiRegister_2, \
                   Address="1", \
                   RegValue="31085", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Status")

        MiiRegister_3 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[2]
        stc.config(MiiRegister_3, \
                   Address="2", \
                   RegValue="32", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PHY Identifier")

        MiiRegister_4 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[3]
        stc.config(MiiRegister_4, \
                   Address="3", \
                   RegValue="24753", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="PHY Identifier")

        MiiRegister_5 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[4]
        stc.config(MiiRegister_5, \
                   Address="4", \
                   RegValue="481", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Auto-Negotiation Advertisement")

        MiiRegister_6 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[5]
        stc.config(MiiRegister_6, \
                   Address="5", \
                   RegValue="19937", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Auto-Negotiation Link Partner Base Page Ability")

        MiiRegister_7 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[6]
        stc.config(MiiRegister_7, \
                   Address="6", \
                   RegValue="5", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Auto-Negotiation Expansion")

        MiiRegister_8 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[7]
        stc.config(MiiRegister_8, \
                   Address="7", \
                   RegValue="8193", \
                   WritableMask="47103", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Auto-Negotiation Next Page Transmit")

        MiiRegister_9 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[8]
        stc.config(MiiRegister_9, \
                   Address="8", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Auto-Negotiation Link Partner Received Next Page")

        MiiRegister_10 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[9]
        stc.config(MiiRegister_10, \
                   Address="9", \
                   RegValue="512", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MASTER-SLAVE Control Register")

        MiiRegister_11 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[10]
        stc.config(MiiRegister_11, \
                   Address="10", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="MASTER-SLAVE Status Register")

        MiiRegister_12 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[11]
        stc.config(MiiRegister_12, \
                   Address="11", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Reserved")

        MiiRegister_13 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[12]
        stc.config(MiiRegister_13, \
                   Address="12", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Reserved")

        MiiRegister_14 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[13]
        stc.config(MiiRegister_14, \
                   Address="13", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Reserved")

        MiiRegister_15 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[14]
        stc.config(MiiRegister_15, \
                   Address="14", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Reserved")

        MiiRegister_16 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[15]
        stc.config(MiiRegister_16, \
                   Address="15", \
                   RegValue="12288", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Extended Status")

        MiiRegister_17 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[16]
        stc.config(MiiRegister_17, \
                   Address="16", \
                   RegValue="16385", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_18 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[17]
        stc.config(MiiRegister_18, \
                   Address="17", \
                   RegValue="768", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_19 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[18]
        stc.config(MiiRegister_19, \
                   Address="18", \
                   RegValue="0", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_20 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[19]
        stc.config(MiiRegister_20, \
                   Address="19", \
                   RegValue="0", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_21 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[20]
        stc.config(MiiRegister_21, \
                   Address="20", \
                   RegValue="0", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_22 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[21]
        stc.config(MiiRegister_22, \
                   Address="21", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_23 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[22]
        stc.config(MiiRegister_23, \
                   Address="22", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_24 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[23]
        stc.config(MiiRegister_24, \
                   Address="23", \
                   RegValue="0", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_25 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[24]
        stc.config(MiiRegister_25, \
                   Address="24", \
                   RegValue="25600", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_26 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[25]
        stc.config(MiiRegister_26, \
                   Address="25", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_27 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[26]
        stc.config(MiiRegister_27, \
                   Address="26", \
                   RegValue="0", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_28 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[27]
        stc.config(MiiRegister_28, \
                   Address="27", \
                   RegValue="65535", \
                   WritableMask="65535", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_29 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[28]
        stc.config(MiiRegister_29, \
                   Address="28", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_30 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[29]
        stc.config(MiiRegister_30, \
                   Address="29", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_31 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[30]
        stc.config(MiiRegister_31, \
                   Address="30", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        MiiRegister_32 = (stc.get(Mii_1, 'children-MiiRegister')).split(' ')[31]
        stc.config(MiiRegister_32, \
                   Address="31", \
                   RegValue="0", \
                   WritableMask="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="Vendor Specific")

        EmulatedDeviceGenParams_1 = stc.create("EmulatedDeviceGenParams", under=Project_1, \
                                               BlockMode="ONE_DEVICE_PER_BLOCK", \
                                               RouterId=(lab_credentials.get('ip_2972')), \
                                               RouterIdStep=(lab_credentials.get('ip_0001')), \
                                               RouterIdSrc="MANUAL", \
                                               Ipv6RouterId=(lab_credentials.get('ip6_0065')), \
                                               Ipv6RouterIdStep=(lab_credentials.get('ip6_0004')), \
                                               Ipv6RouterIdSrc="MANUAL", \
                                               Role="", \
                                               DeviceTags="", \
                                               DuplicateNameResolution="SKIP_BLOCK_INDEX", \
                                               DeviceName="Device $(BlockIndex)", \
                                               BlockIndex="1", \
                                               PortType="ETHERNET", \
                                               Count="1", \
                                               CountBlockPerPort="1", \
                                               CountPerBlock="1", \
                                               GroupAssignmentMode="GROUPS_PER_PORT", \
                                               StepOrder="", \
                                               PreviewMaxCount="1000", \
                                               PreviewMode="FULL", \
                                               PreviewMaxCountPerIncrementLevel="3", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="EmulatedDeviceGenParams 1")

        DeviceGenIpv4IfParams_1 = stc.create("DeviceGenIpv4IfParams", under=EmulatedDeviceGenParams_1, \
                                             PrefixLength="24", \
                                             Addr=(lab_credentials.get('ip_3004')), \
                                             AddrStep=(lab_credentials.get('ip_0001')), \
                                             Gateway=(lab_credentials.get('ip_3008')), \
                                             GatewayStep=(("0.0.0.0")), \
                                             TosType="TOS", \
                                             Tos="192", \
                                             Active="TRUE", \
                                             LocalActive="TRUE", \
                                             Name="DeviceGenIpv4IfParams 1")

        DeviceGenLinkedStep_1 = stc.create("DeviceGenLinkedStep", under=DeviceGenIpv4IfParams_1, \
                                           PropertyId="Addr", \
                                           LinkToId="port", \
                                           Step=(lab_credentials.get('ip_0008')), \
                                           Active="TRUE", \
                                           LocalActive="TRUE", \
                                           Name="DeviceGenLinkedStep 1")

        DeviceGenEthIIIfParams_1 = stc.create("DeviceGenEthIIIfParams", under=EmulatedDeviceGenParams_1, \
                                              SrcMac=("00:10:94:00:00:02"), \
                                              SrcMacStep=("00:00:00:00:00:01"), \
                                              UseDefaultPhyMac="FALSE", \
                                              EnableRfc4814Addresses="FALSE", \
                                              RandomSeedValue="4814", \
                                              Active="TRUE", \
                                              LocalActive="TRUE", \
                                              Name="DeviceGenEthIIIfParams 1")

        BgpDeviceGenProtocolParams_1 = stc.create("BgpDeviceGenProtocolParams", under=EmulatedDeviceGenParams_1, \
                                                  IpVersion="IPV4", \
                                                  BgpMode="IBGP", \
                                                  DutIpv4Addr=(lab_credentials.get('ip_3002')), \
                                                  DutIpv4AddrStep=(("0.0.0.0")), \
                                                  DutIpv6Addr=(lab_credentials.get('ip6_0005')), \
                                                  DutIpv6AddrStep=("::"), \
                                                  UseGatewayAsDutIpAddr="TRUE", \
                                                  AsNum="100", \
                                                  AsNumStep="0", \
                                                  DutAs="100", \
                                                  DutAsStep="0", \
                                                  Enable4ByteAsNum="FALSE", \
                                                  Enable4ByteDutAsNum="FALSE", \
                                                  AsNum4Byte="1.1", \
                                                  AsNum4ByteStep="0", \
                                                  DutAsNum4Byte="1.1001", \
                                                  DutAsNum4ByteStep="0", \
                                                  GracefulRestart="FALSE", \
                                                  EnableBfd="FALSE", \
                                                  Active="TRUE", \
                                                  LocalActive="TRUE", \
                                                  Name="BgpDeviceGenProtocolParams 1")

        BgpAuthenticationParams_1 = \
        (stc.get(BgpDeviceGenProtocolParams_1, 'children-BgpAuthenticationParams')).split(' ')[0]
        stc.config(BgpAuthenticationParams_1, \
                   Authentication="NONE", \
                   Password="Spirent", \
                   Md5KeyId="1", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpAuthenticationParams 1")

        EmulatedDevice_1 = stc.create("EmulatedDevice", under=Project_1, \
                                      DeviceCount="1", \
                                      EnablePingResponse="FALSE", \
                                      RouterId=(lab_credentials.get('ip_1244')), \
                                      RouterIdStep=(lab_credentials.get('ip_0001')), \
                                      Ipv6RouterId=(lab_credentials.get('ip6_0064')), \
                                      Ipv6RouterIdStep=(lab_credentials.get('ip6_0004')), \
                                      ReadOnly="FALSE", \
                                      Active="TRUE", \
                                      LocalActive="TRUE", \
                                      Name="Device 1")

        Ipv4If_2 = stc.create("Ipv4If", under=EmulatedDevice_1, \
                              Address=(lab_credentials.get('ip_1244')), \
                              AddrStep=(lab_credentials.get('ip_0001')), \
                              AddrStepMask=(("255.255.255.255")), \
                              SkipReserved="TRUE", \
                              AddrList="", \
                              AddrRepeatCount="0", \
                              AddrResolver="default", \
                              PrefixLength="24", \
                              UsePortDefaultIpv4Gateway="FALSE", \
                              Gateway=(lab_credentials.get('ip_1243')), \
                              GatewayStep=(("0.0.0.0")), \
                              GatewayRepeatCount="0", \
                              GatewayRecycleCount="0", \
                              UseIpAddrRangeSettingsForGateway="FALSE", \
                              GatewayList="", \
                              ResolveGatewayMac="TRUE", \
                              GatewayMac=("00:00:01:00:00:01"), \
                              GatewayMacResolver="default", \
                              Ttl="255", \
                              TosType="TOS", \
                              Tos="192", \
                              NeedsAuthentication="FALSE", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="TRUE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name="IPv4 2")

        EthIIIf_2 = stc.create("EthIIIf", under=EmulatedDevice_1, \
                               SourceMac=("00:10:94:00:00:01"), \
                               SrcMacStep=("00:00:00:00:00:01"), \
                               SrcMacList="", \
                               SrcMacStepMask=("00:00:ff:ff:ff:ff"), \
                               SrcMacRepeatCount="0", \
                               Authenticator="default", \
                               UseDefaultPhyMac="FALSE", \
                               IfCountPerLowerIf="1", \
                               IfRecycleCount="0", \
                               IsDecorated="FALSE", \
                               IsLoopbackIf="FALSE", \
                               IsRange="TRUE", \
                               IsDirectlyConnected="TRUE", \
                               IsRealism="FALSE", \
                               Active="TRUE", \
                               LocalActive="TRUE", \
                               Name="EthernetII 2")

        BgpRouterConfig_1 = stc.create("BgpRouterConfig", under=EmulatedDevice_1, \
                                       DutIpv4AddrCollectionType="INCREMENT", \
                                       KeepAliveInterval="30", \
                                       HoldTimeInterval="90", \
                                       Initiate="TRUE", \
                                       CustomizedAfi="FALSE", \
                                       GracefulRestart="FALSE", \
                                       RestartTime="90", \
                                       RestartDelay="1", \
                                       EnableEorMarker="FALSE", \
                                       MinLabel="16", \
                                       MaxLabel="1048575", \
                                       AsNum="105", \
                                       DutAsNum="100", \
                                       UseGatewayAsDut="TRUE", \
                                       DutIpv4Addr="null", \
                                       DutIpv4AddrList=(lab_credentials.get('ip_2991')), \
                                       DutIpv6Addr="null", \
                                       IpVersion="IPV4", \
                                       BgpSessionIpAddress="INTERFACE_IP", \
                                       Ttl="255", \
                                       Tos="192", \
                                       ViewRoutes="FALSE", \
                                       EnableEventLog="FALSE", \
                                       EnablePackRoutes="FALSE", \
                                       EnableRouteTargetFilter="FALSE", \
                                       RouteRefreshMode="NONE", \
                                       EnableAddPath="FALSE", \
                                       AddPathMode="SEND_AND_RECEIVE_ADD_PATH", \
                                       Enable4ByteAsNum="FALSE", \
                                       Enable4ByteDutAsNum="FALSE", \
                                       AsNum4Byte="1.1", \
                                       DutAsNum4Byte="1.1001", \
                                       EnableBfd="FALSE", \
                                       Synchronization="FALSE", \
                                       EnableSr="FALSE", \
                                       TTLValue="255", \
                                       EnableMplsBypass="FALSE", \
                                       IfHandleList="1", \
                                       OldIfHandleList="1", \
                                       UsePartialBlockState="FALSE", \
                                       Active="TRUE", \
                                       LocalActive="TRUE", \
                                       Name="BGP 1")

        BgpAuthenticationParams_2 = (stc.get(BgpRouterConfig_1, 'children-BgpAuthenticationParams')).split(' ')[0]
        stc.config(BgpAuthenticationParams_2, \
                   Authentication="NONE", \
                   Password="Spirent", \
                   Md5KeyId="1", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpAuthenticationParams 2")

        BgpAsNumModifier_1 = (stc.get(BgpRouterConfig_1, 'children-BgpAsNumModifier')).split(' ')[0]
        stc.config(BgpAsNumModifier_1, \
                   StepValue="1", \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="AS Number Modifier 1")

        BgpDutAsNumModifier_1 = (stc.get(BgpRouterConfig_1, 'children-BgpDutAsNumModifier')).split(' ')[0]
        stc.config(BgpDutAsNumModifier_1, \
                   StepValue="0", \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="DUT AS Number Modifier 1")

        Bgp4ByteAsNumModifier_1 = (stc.get(BgpRouterConfig_1, 'children-Bgp4ByteAsNumModifier')).split(' ')[0]
        stc.config(Bgp4ByteAsNumModifier_1, \
                   StepValue="0.1", \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="4-Byte AS Number Modifier 1")

        Bgp4ByteDutAsNumModifier_1 = (stc.get(BgpRouterConfig_1, 'children-Bgp4ByteDutAsNumModifier')).split(' ')[0]
        stc.config(Bgp4ByteDutAsNumModifier_1, \
                   StepValue="0.1", \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="4-Byte DUT AS Number Modifier 1")

        BgpDutIpv4AddrModifier_1 = (stc.get(BgpRouterConfig_1, 'children-BgpDutIpv4AddrModifier')).split(' ')[0]
        stc.config(BgpDutIpv4AddrModifier_1, \
                   StepValue=(lab_credentials.get('ip_0001')), \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="DUT IPv4 Address Modifier 1")

        BgpDutIpv6AddrModifier_1 = (stc.get(BgpRouterConfig_1, 'children-BgpDutIpv6AddrModifier')).split(' ')[0]
        stc.config(BgpDutIpv6AddrModifier_1, \
                   StepValue=(lab_credentials.get('ip6_0004')), \
                   RepeatCount="0", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="DUT IPv6 Address Modifier 1")

        BgpIpv4RouteConfig_1 = stc.create("BgpIpv4RouteConfig", under=BgpRouterConfig_1, \
                                          UseDeviceAddressAsNextHop="FALSE", \
                                          NextHop=(lab_credentials.get('ip_1244')), \
                                          NextHopIncrement=(lab_credentials.get('ip_0001')), \
                                          NextHopIncrementPerRouter=(lab_credentials.get('ip_0001')), \
                                          NextHopAddrType="IPV4", \
                                          Ipv6NextHop="null", \
                                          Ipv6NextHopIncrement=(lab_credentials.get('ip6_0004')), \
                                          Ipv6NextHopIncrementPerRouter=(lab_credentials.get('ip6_0004')), \
                                          Ipv6LocalNextHop="null", \
                                          Ipv6LocalNextHopIncrementPerRouter=(lab_credentials.get('ip6_0004')), \
                                          NextHopList=(lab_credentials.get('ip_0013')), \
                                          Ipv6NextHopList=(lab_credentials.get('ip6_0064')), \
                                          NextHopCount="1", \
                                          PrefixLengthIncrement="1", \
                                          PrefixLengthCount="1", \
                                          ExcludeAttributes="0", \
                                          AigpPresent="FALSE", \
                                          AigpMetric="10", \
                                          AigpMetricIncrement="0", \
                                          AtomicAggregatePresent="FALSE", \
                                          AggregatorAs="", \
                                          AggregatorIp="null", \
                                          Origin="IGP", \
                                          OriginatorId="null", \
                                          Community="LOCAL_AS", \
                                          CommunityIncrement="1:1", \
                                          CommunityPerBlockCount="1", \
                                          RouteSubAfi="UNICAST", \
                                          EnableSegmentedNextHop="FALSE", \
                                          AsNum="0", \
                                          RouteLabel="FIXED", \
                                          CustomMplsLabel="FALSE", \
                                          MplsLabel="", \
                                          MplsLabelStep="", \
                                          WithdrawMplsLabel="TRUE", \
                                          AddPathIdentifier="1", \
                                          AddPathIdentifierIncrement="0", \
                                          NextHopType="NEXTHOP_INCREMENT", \
                                          MdtIpv4Addr=(("0.0.0.0")), \
                                          MdtGroupAddr=(("0.0.0.0")), \
                                          Srv6SubTlvType="1", \
                                          Srv6LocLength="64", \
                                          Srv6Loc=(lab_credentials.get('ip6_0084')), \
                                          Srv6LocStep=(lab_credentials.get('ip6_0004')), \
                                          Srv6FuncLength="32", \
                                          Srv6Func="CUSTOM", \
                                          Srv6FuncOpcode="0", \
                                          Srv6ArgLength="8", \
                                          Srv6Arguments="0", \
                                          Ipv6LocLength="64", \
                                          Ipv6Loc=(lab_credentials.get('ip6_0825')), \
                                          Ipv6LocStep=(lab_credentials.get('ip6_0004')), \
                                          Ipv6FuncLength="8", \
                                          Ipv6FuncOpcode="0", \
                                          Ipv6ArgLength="48", \
                                          Ipv6Arguments="0", \
                                          ExtendedCommunity="", \
                                          ExtendedCommunityIncrement="", \
                                          ExtendedCommunityPerBlockCount="1", \
                                          InsertRtImport="FALSE", \
                                          BgpSrTlvFlags="LABEL_INDEX", \
                                          OverrideGlobalSrgb="FALSE", \
                                          SessionIpVersion="IPV4", \
                                          Med="55", \
                                          MedIncrement="0", \
                                          MedIncrementPerRouter="0", \
                                          LocalPreference="10", \
                                          LocalPreferenceIncrement="0", \
                                          LocalPreferenceIncrementPerRouter="0", \
                                          AsPath="105 666 777 888", \
                                          AsPathIncrement="", \
                                          AsPathPerBlockCount="1", \
                                          AsPathIncrementPerRouter="1", \
                                          AsPathSegmentType="SEQUENCE", \
                                          ClusterIdList="", \
                                          IsEditable="TRUE", \
                                          RouteCategory="UNIQUE", \
                                          Active="TRUE", \
                                          LocalActive="TRUE", \
                                          Name="BgpIpv4RouteConfig 1")

        Ipv4NetworkBlock_1 = (stc.get(BgpIpv4RouteConfig_1, 'children-Ipv4NetworkBlock')).split(' ')[0]
        stc.config(Ipv4NetworkBlock_1, \
                   StartIpList=(lab_credentials.get('ip_2588')), \
                   PrefixLength="32", \
                   NetworkCount="30000", \
                   AddrIncrement="1", \
                   NetworkInterfaceWithIpList="FALSE", \
                   AddrModifierTypePerDevice="CONTINUOUS", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name=("BGP Route " + lab_credentials.get('ip_2588') + "-" + lab_credentials.get('ip_2590') + "/32"))

        BgpVpnRouteConfig_1 = (stc.get(BgpIpv4RouteConfig_1, 'children-BgpVpnRouteConfig')).split(' ')[0]
        stc.config(BgpVpnRouteConfig_1, \
                   RouteOrigin="", \
                   RouteDistinguisher="100:1", \
                   RouteTarget="100:1", \
                   RouteDistinguisherStep="0:1", \
                   RouteTargetStep="0:1", \
                   VrfCount="1", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="BgpVpnRouteConfig 1")

        BgpCapabilityConfig_1 = stc.create("BgpCapabilityConfig", under=BgpRouterConfig_1, \
                                           Afi="1", \
                                           SubAfi="1", \
                                           RequestRouteRefresh="TRUE", \
                                           Active="TRUE", \
                                           LocalActive="TRUE", \
                                           Name="BgpCapabilityConfig 1")

        MplsIf_1 = stc.create("MplsIf", under=EmulatedDevice_1, \
                              Label="1", \
                              LabelResolver="Bgp", \
                              LabelStep="1", \
                              LabelList="", \
                              LabelRepeatCount="0", \
                              ExperimentalBits="0", \
                              TTL="0", \
                              StackBit="0", \
                              DstMac=("00:00:01:00:00:01"), \
                              DstMacList="", \
                              EvpnMplsIRBMode="NONE", \
                              IfCountPerLowerIf="1", \
                              IfRecycleCount="0", \
                              IsDecorated="FALSE", \
                              IsLoopbackIf="FALSE", \
                              IsRange="FALSE", \
                              IsDirectlyConnected="TRUE", \
                              IsRealism="FALSE", \
                              Active="TRUE", \
                              LocalActive="TRUE", \
                              Name=("Device 1 (BGP Router " + lab_credentials.get('ip_1244') + " DUT )"))

        BgpRouteGenParams_1 = stc.create("BgpRouteGenParams", under=Project_1, \
                                         EnableLinkState="FALSE", \
                                         IgpProtocols="OSPFV2", \
                                         AreaNumber="2", \
                                         BackboneHeadendRoutersNumber="2", \
                                         HeadendRoutersPerArea="2", \
                                         AbrNumber="ONE", \
                                         Ipv4AddrStart=(lab_credentials.get('ip_0008')), \
                                         Ipv4AddrEnd=(lab_credentials.get('ip_3139')), \
                                         IfPrefixLength="24", \
                                         SystemIdStart=("10:00:00:00:00:01"), \
                                         SystemIdStep=("00:00:00:00:00:01"), \
                                         RouterIdStart=(lab_credentials.get('ip_0009')), \
                                         RouterIdStep=(lab_credentials.get('ip_0001')), \
                                         EnableLoopbackAdvertisement="FALSE", \
                                         TeEnabled="FALSE", \
                                         IgpMetricEnabled="FALSE", \
                                         IgpMetricType="OSPFV2", \
                                         SrEnabled="FALSE", \
                                         OverrideGlobalSrgb="FALSE", \
                                         SrSidLabelType="LABEL", \
                                         SrCapValue="100", \
                                         SrCapRange="100", \
                                         SrAlgorithms="0", \
                                         SrIpv4PrefixSid="0", \
                                         SrIpv4PrefixSidStep="1", \
                                         SrAdjValue="9001", \
                                         IncrementIgpMetric="FALSE", \
                                         IncrementSrWeight="FALSE", \
                                         IncrementIpv4PrefixMetric="TRUE", \
                                         IncrementTeRsvrBandwidth="FALSE", \
                                         IncrementTeUnRsvrBandwidth="FALSE", \
                                         TeRsvrBandwidthStep="10000", \
                                         TeUnRsvrBandwidth0Step="100000", \
                                         TeUnRsvrBandwidth1Step="100000", \
                                         TeUnRsvrBandwidth2Step="100000", \
                                         TeUnRsvrBandwidth3Step="100000", \
                                         TeUnRsvrBandwidth4Step="100000", \
                                         TeUnRsvrBandwidth5Step="100000", \
                                         TeUnRsvrBandwidth6Step="100000", \
                                         TeUnRsvrBandwidth7Step="100000", \
                                         Active="TRUE", \
                                         LocalActive="TRUE", \
                                         Name="BgpRouteGenParams 1")

        Ipv4RouteGenParams_1 = stc.create("Ipv4RouteGenParams", under=BgpRouteGenParams_1, \
                                          IpAddrStart=(lab_credentials.get('ip_0008')), \
                                          IpAddrEnd=(lab_credentials.get('ip_3139')), \
                                          PrefixLengthStart="24", \
                                          PrefixLengthEnd="24", \
                                          PrefixLengthDist="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0", \
                                          EmulatedRouters="NONE", \
                                          SimulatedRouters="ALL", \
                                          Count="1000", \
                                          PrefixLengthDistType="FIXED", \
                                          DuplicationPercentage="0", \
                                          DisableRouteAggregation="FALSE", \
                                          WeightRouteAssignment="BYROUTERS", \
                                          EnableIpAddrOverride="TRUE", \
                                          CreateMultipleRouteBlocks="FALSE", \
                                          RoutesPerBlock="0", \
                                          UseIpAddrIncrement="FALSE", \
                                          IpAddrIncrement="1", \
                                          Active="TRUE", \
                                          LocalActive="TRUE", \
                                          Name="Ipv4RouteGenParams 1")

        BgpRouteGenRouteAttrParams_1 = stc.create("BgpRouteGenRouteAttrParams", under=Ipv4RouteGenParams_1, \
                                                  RouteSubAfi="UNICAST", \
                                                  SrLabelIndex="0", \
                                                  AsPathLengthDistType="FIXED", \
                                                  AsPathLengthValues="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 19 23 28 41", \
                                                  AsPathLengthDist="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0", \
                                                  PrimaryAsPathSuffix="56919 60853 23380 47598 39029 44849 57240 59744 57914 16857", \
                                                  SecondaryAsPathSuffix="", \
                                                  PrimaryAsPathIncrement="", \
                                                  SecondaryAsPathIncrement="", \
                                                  Med="null", \
                                                  MedIncrement="0", \
                                                  LocalPreference="10", \
                                                  LocalPreferenceIncrement="0", \
                                                  UseIpv4DeviceInterfaceAddrAsNextHop="TRUE", \
                                                  NextHop=(lab_credentials.get('ip_0013')), \
                                                  Ipv4NextHopIncrement=(lab_credentials.get('ip_0001')), \
                                                  Ipv4NextHopCount="1", \
                                                  Ipv4PrefixLengthIncrement="1", \
                                                  Ipv4PrefixLengthCount="1", \
                                                  UseIpv6DeviceInterfaceAddrAsNextHop="TRUE", \
                                                  Ipv6NextHop=(lab_credentials.get('ip6_0064')), \
                                                  Ipv6NextHopIncrement=("::"), \
                                                  Ipv6NextHopCount="1", \
                                                  Ipv6PrefixLengthIncrement="1", \
                                                  Ipv6PrefixLengthCount="1", \
                                                  Active="TRUE", \
                                                  LocalActive="TRUE", \
                                                  Name="BgpRouteGenRouteAttrParams 1")

        Ipv6RouteGenParams_1 = stc.create("Ipv6RouteGenParams", under=BgpRouteGenParams_1, \
                                          IpAddrStart=(lab_credentials.get('ip6_0063')), \
                                          IpAddrEnd=(lab_credentials.get('ip6_0731')), \
                                          PrefixLengthStart="64", \
                                          PrefixLengthEnd="64", \
                                          PrefixLengthDist="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0", \
                                          EmulatedRouters="NONE", \
                                          SimulatedRouters="ALL", \
                                          Count="0", \
                                          PrefixLengthDistType="FIXED", \
                                          DuplicationPercentage="0", \
                                          DisableRouteAggregation="FALSE", \
                                          WeightRouteAssignment="BYROUTERS", \
                                          EnableIpAddrOverride="TRUE", \
                                          CreateMultipleRouteBlocks="FALSE", \
                                          RoutesPerBlock="0", \
                                          UseIpAddrIncrement="FALSE", \
                                          IpAddrIncrement="1", \
                                          Active="TRUE", \
                                          LocalActive="TRUE", \
                                          Name="Ipv6RouteGenParams 1")

        BgpRouteGenRouteAttrParams_2 = stc.create("BgpRouteGenRouteAttrParams", under=Ipv6RouteGenParams_1, \
                                                  RouteSubAfi="UNICAST", \
                                                  SrLabelIndex="0", \
                                                  AsPathLengthDistType="FIXED", \
                                                  AsPathLengthValues="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 19 23 28 41", \
                                                  AsPathLengthDist="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0", \
                                                  PrimaryAsPathSuffix="", \
                                                  SecondaryAsPathSuffix="", \
                                                  PrimaryAsPathIncrement="", \
                                                  SecondaryAsPathIncrement="", \
                                                  Med="null", \
                                                  MedIncrement="0", \
                                                  LocalPreference="10", \
                                                  LocalPreferenceIncrement="0", \
                                                  UseIpv4DeviceInterfaceAddrAsNextHop="TRUE", \
                                                  NextHop=(lab_credentials.get('ip_0013')), \
                                                  Ipv4NextHopIncrement=(lab_credentials.get('ip_0001')), \
                                                  Ipv4NextHopCount="1", \
                                                  Ipv4PrefixLengthIncrement="1", \
                                                  Ipv4PrefixLengthCount="1", \
                                                  UseIpv6DeviceInterfaceAddrAsNextHop="TRUE", \
                                                  Ipv6NextHop=(lab_credentials.get('ip6_0064')), \
                                                  Ipv6NextHopIncrement=("::"), \
                                                  Ipv6NextHopCount="1", \
                                                  Ipv6PrefixLengthIncrement="1", \
                                                  Ipv6PrefixLengthCount="1", \
                                                  Active="TRUE", \
                                                  LocalActive="TRUE", \
                                                  Name="BgpRouteGenRouteAttrParams 2")

        BgpLsNoneBackboneTopologyGenParams_1 = stc.create("BgpLsNoneBackboneTopologyGenParams",
                                                          under=BgpRouteGenParams_1, \
                                                          Active="TRUE", \
                                                          LocalActive="TRUE", \
                                                          Name="BgpLsNoneBackboneTopologyGenParams 1")

        TreeTopologyGenParams_1 = stc.create("TreeTopologyGenParams", under=BgpLsNoneBackboneTopologyGenParams_1, \
                                             NumSimulatedRouters="6", \
                                             IfType="POINT_TO_POINT", \
                                             MaxIfPerRouter="3", \
                                             MaxRoutersPerTransitNetwork="3", \
                                             Active="TRUE", \
                                             LocalActive="TRUE", \
                                             Name="TreeTopologyGenParams 1")

        BgpLsBackboneTopologyGenParams_1 = stc.create("BgpLsBackboneTopologyGenParams", under=BgpRouteGenParams_1, \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="BgpLsBackboneTopologyGenParams 1")

        FullMeshTopologyGenParams_1 = stc.create("FullMeshTopologyGenParams", under=BgpLsBackboneTopologyGenParams_1, \
                                                 NumRouters="4", \
                                                 EmulatedRouterPos="ATTACHED_TO_MESH", \
                                                 Active="TRUE", \
                                                 LocalActive="TRUE", \
                                                 Name="FullMeshTopologyGenParams 1")

        TeParams_1 = (stc.get(BgpRouteGenParams_1, 'children-TeParams')).split(' ')[0]
        stc.config(TeParams_1, \
                   SubTlv="0", \
                   BandwidthUnit="BYTES_PER_SEC", \
                   TeLocalIpv4Addr=(("0.0.0.0")), \
                   TeRemoteIpv4Addr=(("0.0.0.0")), \
                   TeLocalIpv6Addr=(lab_credentials.get('ip6_0063')), \
                   TeRemoteIpv6Addr=(lab_credentials.get('ip6_0063')), \
                   TeGroup="1", \
                   TeMaxBandwidth="100000", \
                   TeRsvrBandwidth="100000", \
                   TeUnRsvrBandwidth0="100000", \
                   TeUnRsvrBandwidth1="100000", \
                   TeUnRsvrBandwidth2="100000", \
                   TeUnRsvrBandwidth3="100000", \
                   TeUnRsvrBandwidth4="100000", \
                   TeUnRsvrBandwidth5="100000", \
                   TeUnRsvrBandwidth6="100000", \
                   TeUnRsvrBandwidth7="100000", \
                   TeDefaultMetric="0", \
                   TeUniLinkDelay="100000", \
                   TeUniLinkDelayAFlag="FALSE", \
                   TeMinMaxUniLinkMinDelay="100000", \
                   TeMinMaxUniLinkMaxDelay="1000000", \
                   TeMinMaxUniLinkDelayAFlag="FALSE", \
                   TeUniDelayVariation="100000", \
                   TeUniLinkLoss="3", \
                   TeUniLinkLossAFlag="FALSE", \
                   TeUniResidualBandwidth="100000", \
                   TeUniAvailableBandwidth="100000", \
                   TeUniUtilizedBandwidth="100000", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="TeParams 1")

        ExposedConfig_1 = stc.create("ExposedConfig", under=Project_1, \
                                     Active="TRUE", \
                                     LocalActive="TRUE", \
                                     Name="ExposedConfig 1")

        DynamicResultView_2 = stc.create("DynamicResultView", under=Project_1, \
                                         ResultSourceClass="Port", \
                                         SaveToConfig="TRUE", \
                                         Identifier="Router Protocols\\BGP Session Detail Results", \
                                         Persistent="TRUE", \
                                         CreatorId="", \
                                         IsDeprecated="FALSE", \
                                         Path="Routing Protocols", \
                                         ResultViewOwner="SYSTEM", \
                                         Description="object://core/DynamicResultView", \
                                         CustomDisplayName="", \
                                         CustomDisplayPath="Routing and MPLS", \
                                         Active="TRUE", \
                                         LocalActive="TRUE", \
                                         Name="BGP Session Detail Results")

        PresentationResultQuery_2 = stc.create("PresentationResultQuery", under=DynamicResultView_2, \
                                               SelectProperties="EmulatedDevice.PortName EmulatedDevice.Name BgpRouterConfig.BgpRouterSession_SessionIndex BgpRouterConfig.BgpRouterSession_Ipv4SrcAddr BgpRouterConfig.BgpRouterSession_Ipv6SrcAddr BgpRouterConfig.BgpRouterSession_State BgpRouterConfig.BgpRouterSession_TxOpenCount BgpRouterConfig.BgpRouterSession_RxOpenCount BgpRouterConfig.BgpRouterSession_TxAdvertisedRouteCount BgpRouterConfig.BgpRouterSession_RxAdvertisedRouteCount BgpRouterConfig.BgpRouterSession_TxWithdrawnRouteCount BgpRouterConfig.BgpRouterSession_RxWithdrawnRouteCount BgpRouterConfig.BgpRouterSession_TxNotificationCount BgpRouterConfig.BgpRouterSession_RxNotificationCount BgpRouterConfig.BgpRouterSession_TxKeepAliveCount BgpRouterConfig.BgpRouterSession_RxKeepAliveCount", \
                                               WhereConditions="", \
                                               GroupByProperties="", \
                                               LimitOffset="0", \
                                               LimitSize="50", \
                                               SortBy="", \
                                               ArchivingOption="NONE", \
                                               ResultState="IDLE", \
                                               ArchivingInterval="10", \
                                               DatabaseFileName="", \
                                               DisableAutoGrouping="FALSE", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="PresentationResultQuery 3")

        ColumnDisplayProperties_4 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="BgpRouterConfig.BgpRouterSession_Ipv4SrcAddr", \
                                               ColumnCaption="IPv4 Source Address", \
                                               ColumnWidth="80", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 1")

        ColumnDisplayProperties_5 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="BgpRouterConfig.BgpRouterSession_Ipv6SrcAddr", \
                                               ColumnCaption="IPv6 Source Address", \
                                               ColumnWidth="80", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 1")

        ColumnDisplayProperties_6 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="BgpRouterConfig.BgpRouterSession_State", \
                                               ColumnCaption="State", \
                                               ColumnWidth="80", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 2")

        ColumnDisplayProperties_7 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="BgpRouterConfig.BgpRouterSession_SessionIndex", \
                                               ColumnCaption="Session", \
                                               ColumnWidth="80", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_8 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="EmulatedDevice.Name", \
                                               ColumnCaption="Device Name", \
                                               ColumnWidth="83", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 4")

        ColumnDisplayProperties_9 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                               ColumnPropertyId="EmulatedDevice.PortName", \
                                               ColumnCaption="Port Name", \
                                               ColumnWidth="0", \
                                               ColumnUnits="0", \
                                               ColumnPrecision="255", \
                                               ColumnGroups="", \
                                               ColumnSortIndex="0", \
                                               Active="TRUE", \
                                               LocalActive="TRUE", \
                                               Name="ColumnDisplayProperties 5")

        ColumnDisplayProperties_10 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_TxNotificationCount", \
                                                ColumnCaption="Tx Notification Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_11 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_RxNotificationCount", \
                                                ColumnCaption="Rx Notification Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_12 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_TxOpenCount", \
                                                ColumnCaption="Tx Open Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_13 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_RxOpenCount", \
                                                ColumnCaption="Rx Open Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_14 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_TxKeepAliveCount", \
                                                ColumnCaption="Tx KeepAlive Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_15 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_RxKeepAliveCount", \
                                                ColumnCaption="Rx KeepAlive Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_16 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_TxAdvertisedRouteCount", \
                                                ColumnCaption="Tx Advertised Route Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_17 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_RxAdvertisedRouteCount", \
                                                ColumnCaption="Rx Advertised Route Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_18 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_TxWithdrawnRouteCount", \
                                                ColumnCaption="Tx Withdrawn Route Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ColumnDisplayProperties_19 = stc.create("ColumnDisplayProperties", under=DynamicResultView_2, \
                                                ColumnPropertyId="BgpRouterConfig.BgpRouterSession_RxWithdrawnRouteCount", \
                                                ColumnCaption="Rx Withdrawn Route Count", \
                                                ColumnWidth="80", \
                                                ColumnUnits="0", \
                                                ColumnPrecision="255", \
                                                ColumnGroups="", \
                                                ColumnSortIndex="0", \
                                                Active="TRUE", \
                                                LocalActive="TRUE", \
                                                Name="ColumnDisplayProperties 3")

        ResultDataSet_2 = stc.create("ResultDataSet", under=Project_1, \
                                     PrimaryClass="Router", \
                                     InternalXmlFormatString="", \
                                     ResultFilterMode="1", \
                                     ResultViewDataOutput="FALSE", \
                                     PageNumber="1", \
                                     RecordsPerPage="100", \
                                     NotifyInterval="1000", \
                                     Identifier="Router Protocols\\BGP Results", \
                                     Persistent="TRUE", \
                                     CreatorId="", \
                                     IsDeprecated="FALSE", \
                                     Path="Routing Protocols", \
                                     ResultViewOwner="SYSTEM", \
                                     Description="object://core/Router", \
                                     CustomDisplayName="", \
                                     CustomDisplayPath="Routing and MPLS", \
                                     Active="TRUE", \
                                     LocalActive="TRUE", \
                                     Name="BGP Results")

        RealTimeResultColumnDefinition_152 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="Port", \
                                                        ColumnPropertyName="PortName", \
                                                        ColumnDescription="DescribeMe", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 333")

        RealTimeResultColumnDefinition_153 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="EmulatedDevice", \
                                                        ColumnPropertyName="Name", \
                                                        ColumnDescription="DescribeMe", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 334")

        RealTimeResultGroupDefinition_11 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_2, \
                                                      GroupName="All Groups", \
                                                      GroupId="core://allgroups/", \
                                                      ColumnClassName="Port EmulatedDevice", \
                                                      ColumnPropertyName="PortName Name", \
                                                      CountQuery="", \
                                                      SqlString="", \
                                                      UseCustomSqlString="FALSE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultGroupDefinition 25")

        RealTimeResultGroupDefinition_12 = stc.create("RealTimeResultGroupDefinition", under=ResultDataSet_2, \
                                                      GroupName="BGP", \
                                                      GroupId="object://customgroup/c00eb90f-0e47-4743-9b4e-f20f1cc69213/Main", \
                                                      ColumnClassName="BgpRouterConfig BgpRouterConfig BgpRouterConfig BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults BgpRouterResults", \
                                                      ColumnPropertyName="RouterState V4RouterState V6RouterState SessionUpCount TxAdvertisedRouteCount TxWithdrawnRouteCount RxAdvertisedRouteCount RxWithdrawnRouteCount TxNotificationCount RxNotificationCount TxAdvertisedUpdateCount TxWithdrawnUpdateCount RxAdvertisedUpdateCount TxKeepAliveCount RxKeepAliveCount TxOpenCount RxOpenCount TxRouteRefreshCount RxRouteRefreshCount LastRxUpdateRouteCount OutstandingRouteCount TxNotifyCode TxNotifySubCode RxNotifyCode RxNotifySubCode TxRtConstraintCount RxRtConstraintCount", \
                                                      CountQuery="", \
                                                      SqlString="SELECT Port.Name AS 'Port Name', EmulatedDevice.Name AS 'Device Name', BgpRouterConfig.RouterState AS 'Router State', BgpRouterConfig.V4RouterState AS 'V4 Router State', BgpRouterConfig.V6RouterState AS 'V6 Router State', BgpRouterResults.SessionUpCount AS 'Session Up Count', BgpRouterResults.TxAdvertisedRouteCount AS 'Tx Advertised Route Count', BgpRouterResults.TxWithdrawnRouteCount AS 'Tx Withdrawn Route Count', BgpRouterResults.RxAdvertisedRouteCount AS 'Rx Advertised Route Count', BgpRouterResults.RxWithdrawnRouteCount AS 'Rx Withdrawn Route Count', BgpRouterResults.TxNotificationCount AS 'Tx Notification Count', BgpRouterResults.RxNotificationCount AS 'Rx Notification Count', BgpRouterResults.TxAdvertisedUpdateCount AS 'Tx Advertised Update Count', BgpRouterResults.TxWithdrawnUpdateCount AS 'Tx Withdrawn Update Count', BgpRouterResults.RxAdvertisedUpdateCount AS 'Rx Advertised Update Count', BgpRouterResults.TxKeepAliveCount AS 'Tx Keepalive Count', BgpRouterResults.RxKeepAliveCount AS 'Rx Keepalive Count', BgpRouterResults.TxOpenCount AS 'Tx Open Count', BgpRouterResults.RxOpenCount AS 'Rx Open Count', BgpRouterResults.TxRouteRefreshCount AS 'Tx Route Refresh Count', BgpRouterResults.RxRouteRefreshCount AS 'Rx Route Refresh Count', BgpRouterResults.LastRxUpdateRouteCount AS 'Last Received Update Route Count', BgpRouterResults.OutstandingRouteCount AS 'Outstanding Route Count', BgpRouterResults.TxNotifyCode AS 'Tx Notify Code', BgpRouterResults.TxNotifySubCode AS 'Tx Notify SubCode', BgpRouterResults.RxNotifyCode AS 'Rx Notify Code', BgpRouterResults.RxNotifySubCode AS 'Rx Notify SubCode', BgpRouterResults.TxRtConstraintCount AS 'Tx RT-Constraint Count', BgpRouterResults.RxRtConstraintCount AS 'Rx RT-Constraint Count' FROM AllDevice AS EmulatedDevice, Port, BgpRouterConfig, BgpRouterResults, RelationTable  WHERE (  RelationTable.Type = 'AffiliationPort' AND  RelationTable.SourceHnd = EmulatedDevice.Handle AND  RelationTable.TargetHnd = Port.Handle AND BgpRouterConfig.ParentHnd = EmulatedDevice.Handle AND BgpRouterResults.ParentHnd = BgpRouterConfig.Handle AND EmulatedDevice.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId AND BgpRouterConfig.DataSetId = @DataSetId AND BgpRouterResults.DataSetId = @DataSetId  AND RelationTable.DataSetId = @DataSetId ) UNION SELECT ExternalDevicePort.Name AS 'Port Name', EmulatedDevice.Name AS 'Device Name', BgpRouterConfig.RouterState AS 'Router State', BgpRouterConfig.V4RouterState AS 'V4 Router State', BgpRouterConfig.V6RouterState AS 'V6 Router State', BgpRouterResults.SessionUpCount AS 'Session Up Count', BgpRouterResults.TxAdvertisedRouteCount AS 'Tx Advertised Route Count', BgpRouterResults.TxWithdrawnRouteCount AS 'Tx Withdrawn Route Count', BgpRouterResults.RxAdvertisedRouteCount AS 'Rx Advertised Route Count', BgpRouterResults.RxWithdrawnRouteCount AS 'Rx Withdrawn Route Count', BgpRouterResults.TxNotificationCount AS 'Tx Notification Count', BgpRouterResults.RxNotificationCount AS 'Rx Notification Count', BgpRouterResults.TxAdvertisedUpdateCount AS 'Tx Advertised Update Count', BgpRouterResults.TxWithdrawnUpdateCount AS 'Tx Withdrawn Update Count', BgpRouterResults.RxAdvertisedUpdateCount AS 'Rx Advertised Update Count', BgpRouterResults.TxKeepAliveCount AS 'Tx Keepalive Count', BgpRouterResults.RxKeepAliveCount AS 'Rx Keepalive Count', BgpRouterResults.TxOpenCount AS 'Tx Open Count', BgpRouterResults.RxOpenCount AS 'Rx Open Count', BgpRouterResults.TxRouteRefreshCount AS 'Tx Route Refresh Count', BgpRouterResults.RxRouteRefreshCount AS 'Rx Route Refresh Count', BgpRouterResults.LastRxUpdateRouteCount AS 'Last Received Update Route Count', BgpRouterResults.OutstandingRouteCount AS 'Outstanding Route Count', BgpRouterResults.TxNotifyCode AS 'Tx Notify Code', BgpRouterResults.TxNotifySubCode AS 'Tx Notify SubCode', BgpRouterResults.RxNotifyCode AS 'Rx Notify Code', BgpRouterResults.RxNotifySubCode AS 'Rx Notify SubCode', BgpRouterResults.TxRtConstraintCount AS 'Tx RT-Constraint Count', BgpRouterResults.RxRtConstraintCount AS 'Rx RT-Constraint Count' FROM AllDevice AS EmulatedDevice, ExternalDevicePort, BgpRouterConfig, BgpRouterResults, Port, RelationTable  WHERE (  RelationTable.Type = 'AffiliationPort' AND  RelationTable.SourceHnd = EmulatedDevice.Handle AND  RelationTable.TargetHnd = Port.Handle AND BgpRouterConfig.ParentHnd = EmulatedDevice.Handle AND BgpRouterResults.ParentHnd = BgpRouterConfig.Handle AND EmulatedDevice.DataSetId = @DataSetId AND ExternalDevicePort.DataSetId = @DataSetId AND BgpRouterConfig.DataSetId = @DataSetId AND BgpRouterResults.DataSetId = @DataSetId AND Port.DataSetId = @DataSetId  AND RelationTable.DataSetId = @DataSetId ) ", \
                                                      UseCustomSqlString="FALSE", \
                                                      Active="TRUE", \
                                                      LocalActive="TRUE", \
                                                      Name="RealTimeResultGroupDefinition 26")

        RealTimeResultColumnDefinition_154 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterConfig", \
                                                        ColumnPropertyName="RouterState", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 337")

        RealTimeResultColumnDefinition_155 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterConfig", \
                                                        ColumnPropertyName="V4RouterState", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 338")

        RealTimeResultColumnDefinition_156 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterConfig", \
                                                        ColumnPropertyName="V6RouterState", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 339")

        RealTimeResultColumnDefinition_157 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="SessionUpCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 340")

        RealTimeResultColumnDefinition_158 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxAdvertisedRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 341")

        RealTimeResultColumnDefinition_159 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxWithdrawnRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 342")

        RealTimeResultColumnDefinition_160 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxAdvertisedRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 343")

        RealTimeResultColumnDefinition_161 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxWithdrawnRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 344")

        RealTimeResultColumnDefinition_162 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxNotificationCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 345")

        RealTimeResultColumnDefinition_163 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxNotificationCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 346")

        RealTimeResultColumnDefinition_164 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxAdvertisedUpdateCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 347")

        RealTimeResultColumnDefinition_165 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxWithdrawnUpdateCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 348")

        RealTimeResultColumnDefinition_166 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxAdvertisedUpdateCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 349")

        RealTimeResultColumnDefinition_167 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxKeepAliveCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 350")

        RealTimeResultColumnDefinition_168 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxKeepAliveCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 351")

        RealTimeResultColumnDefinition_169 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxOpenCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 352")

        RealTimeResultColumnDefinition_170 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxOpenCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 353")

        RealTimeResultColumnDefinition_171 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxRouteRefreshCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 354")

        RealTimeResultColumnDefinition_172 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxRouteRefreshCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 355")

        RealTimeResultColumnDefinition_173 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="LastRxUpdateRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 356")

        RealTimeResultColumnDefinition_174 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="OutstandingRouteCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 357")

        RealTimeResultColumnDefinition_175 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxNotifyCode", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 358")

        RealTimeResultColumnDefinition_176 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxNotifySubCode", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 359")

        RealTimeResultColumnDefinition_177 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxNotifyCode", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 360")

        RealTimeResultColumnDefinition_178 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxNotifySubCode", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 361")

        RealTimeResultColumnDefinition_179 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="TxRtConstraintCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 362")

        RealTimeResultColumnDefinition_180 = stc.create("RealTimeResultColumnDefinition", under=ResultDataSet_2, \
                                                        ColumnClassName="BgpRouterResults", \
                                                        ColumnPropertyName="RxRtConstraintCount", \
                                                        ColumnDescription="", \
                                                        ColumnWidth="0", \
                                                        ColumnUnits="0", \
                                                        ColumnPrecision="2", \
                                                        ColumnSortType="NONE", \
                                                        Active="TRUE", \
                                                        LocalActive="TRUE", \
                                                        Name="RealTimeResultColumnDefinition 363")

        ResultQuery_3 = stc.create("ResultQuery", under=ResultDataSet_2, \
                                   ConfigClassId="bgprouterconfig", \
                                   ResultClassId="bgprouterresults", \
                                   PropertyIdArray="bgprouterresults.sessionupcount bgprouterresults.txadvertisedroutecount bgprouterresults.txwithdrawnroutecount bgprouterresults.rxadvertisedroutecount bgprouterresults.rxwithdrawnroutecount bgprouterresults.txnotificationcount bgprouterresults.rxnotificationcount bgprouterresults.txadvertisedupdatecount bgprouterresults.txwithdrawnupdatecount bgprouterresults.rxadvertisedupdatecount bgprouterresults.txkeepalivecount bgprouterresults.rxkeepalivecount bgprouterresults.txopencount bgprouterresults.rxopencount bgprouterresults.txrouterefreshcount bgprouterresults.rxrouterefreshcount bgprouterresults.lastrxupdateroutecount bgprouterresults.outstandingroutecount bgprouterresults.txnotifycode bgprouterresults.txnotifysubcode bgprouterresults.rxnotifycode bgprouterresults.rxnotifysubcode bgprouterresults.txrtconstraintcount bgprouterresults.rxrtconstraintcount", \
                                   ResultOptions="", \
                                   ArchivingOption="NONE", \
                                   InternalCookie="", \
                                   Active="TRUE", \
                                   LocalActive="TRUE", \
                                   Name="ResultQuery 6")

        AutomationOptions_1 = (stc.get(system1, 'children-AutomationOptions')).split(' ')[0]
        stc.config(AutomationOptions_1, \
                   CommandTimeout="3600", \
                   LogLevel="WARN", \
                   LogTo="stdout", \
                   MaxBackup="0", \
                   MaxFileSizeInMB="10", \
                   SuppressTclErrors="FALSE", \
                   AutoSubscribe="FALSE", \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="AutomationOptions 1")

        PhysicalChassisManager_1 = stc.create("PhysicalChassisManager", under=system1, \
                                              RawImageArchiveDir="", \
                                              FirmwareArchiveDir="", \
                                              Active="TRUE", \
                                              LocalActive="TRUE", \
                                              Name="PhysicalChassisManager 1")

        Sequencer_1 = stc.create("Sequencer", under=system1, \
                                 CurrentSubCommandName="", \
                                 Active="TRUE", \
                                 LocalActive="TRUE", \
                                 Name="Sequencer")

        IfManager_1 = stc.create("IfManager", under=system1, \
                                 Active="TRUE", \
                                 LocalActive="TRUE", \
                                 Name="IfManager 1")

        LinkRegistry_1 = stc.create("LinkRegistry", under=system1, \
                                    Active="TRUE", \
                                    LocalActive="TRUE", \
                                    Name="LinkRegistry 1")

        FeatureSupportedVersion_1 = (stc.get(system1, 'children-FeatureSupportedVersion')).split(' ')[0]
        stc.config(FeatureSupportedVersion_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="FeatureSupportedVersion 1")

        ActiveEventManager_1 = (stc.get(system1, 'children-ActiveEventManager')).split(' ')[0]
        stc.config(ActiveEventManager_1, \
                   Active="TRUE", \
                   LocalActive="TRUE", \
                   Name="ActiveEventManager 1")

        SequencerGroupCommand_1 = stc.create("SequencerGroupCommand", under=system1, \
                                             ExecutionMode="BACKGROUND", \
                                             GroupCategory="CLEANUP_COMMAND", \
                                             AutoDestroy="FALSE", \
                                             ExecuteSynchronous="FALSE", \
                                             ProgressEnable="TRUE", \
                                             ProgressIsSafeCancel="TRUE", \
                                             Active="TRUE", \
                                             LocalActive="TRUE", \
                                             Name="Cleanup Commands")

        # Set up relationships
        stc.config(Project_1, **{"DefaultSelection-targets": [FrameLengthDistribution_1, CustomFillPattern_1]})
        stc.config(Port_1, **{"AffiliationPort-sources": [EmulatedDevice_1]})
        stc.config(Port_1, **{"ActivePhy-targets": [EthernetCopper_1]})
        stc.config(Tags_1, **{"DefaultTag-targets": [Tag_1, Tag_2, Tag_3, Tag_4, Tag_5, Tag_6]})
        stc.config(PerspectiveNode_1,
                   **{"PerspectiveChild-targets": [ResultDataSet_1, DynamicResultView_1, ResultDataSet_2]})
        stc.config(PerspectiveNode_2,
                   **{"PerspectiveChild-targets": [ResultDataSet_1, DynamicResultView_1, ResultDataSet_2]})
        stc.config(Host_1, **{"TopLevelIf-targets": [Ipv4If_1, Ipv6If_1, Ipv6If_2]})
        stc.config(Ipv4If_1, **{"StackedOnEndpoint-targets": [EthIIIf_1]})
        stc.config(Ipv6If_1, **{"StackedOnEndpoint-targets": [EthIIIf_1]})
        stc.config(Ipv6If_2, **{"StackedOnEndpoint-targets": [EthIIIf_1]})
        stc.config(AnalyzerConfig_1, **{"ActiveHistogram-targets": [LatencyHistogram_1]})
        stc.config(EmulatedDeviceGenParams_1, **{"SelectedPort-targets": [Port_1]})
        stc.config(EmulatedDeviceGenParams_1, **{"DeviceGenTopLevelIf-targets": [DeviceGenIpv4IfParams_1]})
        stc.config(DeviceGenIpv4IfParams_1, **{"DeviceGenStackedOnIf-targets": [DeviceGenEthIIIfParams_1]})
        stc.config(EmulatedDevice_1, **{"TopLevelIf-targets": [Ipv4If_2]})
        stc.config(EmulatedDevice_1, **{"PrimaryIf-targets": [Ipv4If_2]})
        stc.config(Ipv4If_2, **{"StackedOnEndpoint-targets": [EthIIIf_2]})
        stc.config(BgpRouterConfig_1, **{"UsesIf-targets": [Ipv4If_2]})
        stc.config(BgpRouterConfig_1, **{"ResolvesInterface-targets": [MplsIf_1]})
        stc.config(BgpRouteGenParams_1, **{"SelectedRouterRelation-targets": [EmulatedDevice_1]})
        stc.config(Ipv4RouteGenParams_1, **{"WizardGeneratedObject-targets": [BgpIpv4RouteConfig_1]})
        stc.config(Sequencer_1, **{"SequencerFinalizeType-targets": [SequencerGroupCommand_1]})

        # Set up handles
        stc.config(ResultQuery_3, ResultRootList=Project_1)
        stc.config(ResultQuery_3, PropertyHandleArray="")
        stc.config(PresentationResultQuery_2, FromObjects=Project_1)
        stc.config(ResultQuery_1, ResultRootList=Project_1)
        stc.config(ResultQuery_1, PropertyHandleArray="")
        stc.config(Sequencer_1, CommandList="")
        stc.config(Sequencer_1, BreakpointList="")
        stc.config(Sequencer_1, DisabledCommandList="")
        stc.config(Sequencer_1, CleanupCommand=SequencerGroupCommand_1)
        stc.config(PresentationResultQuery_1, FromObjects=Project_1)
        stc.config(SequencerGroupCommand_1, CommandList="")
        stc.config(ResultQuery_2, ResultRootList=Project_1)
        stc.config(ResultQuery_2, PropertyHandleArray="")

        stc.config('system1', IsLoadingFromConfiguration='false')

        if len(portLocations) > 0:
            cmdResult = stc.perform('GetObjects', ClassName='Port', Condition='IsVirtual=false')
            ports = cmdResult['ObjectList'].split()
            idx = 0
            for port in ports:
                stc.config(port, location=portLocations[idx])
                idx += 1

        stc.config('project1.testResultSetting', saveResultsRelativeTo='NONE', resultsDirectory=resultsDir)
        stc.config('system1.sequencer', errorHandler='STOP_ON_ERROR')

        self.step.genStep("Perform the logical to physical port mapping, connect to the chassis' and reserve ports")
        stc.perform('attachPorts')
        stc.sleep(60)

        self.step.genStep('Start device to enable Spirent BGP')
        stc.perform('deviceStart')
        stc.sleep(30)

        self.step.genStep('Writes the logical information held in memory on the workstation to the ports in the STC chassis')
        stc.apply()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Stop device to disable Spirent BGP')
            self.stc.perform('deviceStop')
            self.stc.sleep(30)
            self.step.genStep('Releasing chassis resources is done by performing the detachPorts command.')
            self.stc.perform('detachPorts')
            self.stc.sleep(30)
            self.stc.apply()
            self.stc.sleep(30)
            self.step.genStep("Release the ports, disconnect from the chassis' and reset the in-memory configuration.")
            self.stc.perform('chassisDisconnectAll')
            self.stc.perform('resetConfig')

            self.step.genStep('Close VMWare ESXi session.')
            self.adminDownAdminUpLanInterface(1)
            self.vmware_sess.close()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('ospf disable')
                sess.execute('write memory', timeout=60)
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
