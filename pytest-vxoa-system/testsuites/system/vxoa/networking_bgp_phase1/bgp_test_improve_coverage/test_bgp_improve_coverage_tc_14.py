import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.test_bgp_on_autop,
    pytest.mark.Test_BGP_Improve_Coverage_TC_14
]
class Test_BGP_Improve_Coverage_TC_14(TestCase):
    """
    VXOA-48563: BGP Test cases to improve automation coverage - TC14;
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        # ECV
        self.sp_names = ['autop-vxa', 'autop-vxb']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vr_names = ['autop-rtrA', 'autop-rtrB1']
        self.vrs = createSpecificVRInfo(self.vr_names)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # Variables
        self.sp1_wan0 = self.tb_params['vxa-wan0-ip']
        self.sp2_wan0 = self.tb_params['vxb-wan0-ip']
        self.vr1_ip = self.tb_params['rtrA-G2']
        self.vr2_ip = self.tb_params['rtrB1-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.pr_type = ['branch', 'branch-transit', 'pe-router']
        self.pr_export_map = {
            'branch': 511,
            'branch-transit': 431,
            'pe-router': 141
        }
        self.pr_pwd = genRandomChar('alphabet', 8)
        # VRs BGP Variables
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 300, self.sp1_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr1_ip, 301, 'enable', 0, 'branch', 511, self.pr_pwd, 'enable', 100, 0, 30, 90, 33]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            },
            '1': {
                'config': ['enable', 400, self.sp2_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr2_ip, 401, 'enable', 0, 'branch', 511, self.pr_pwd, 'enable', 100, 0, 30, 90, 44]
                ],
                'subnet': [(lab_credentials.get('ip_0169') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 301,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 33,
                'neighbor': [
                    [self.sp1_wan0, 300, self.pr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '3131', 100, 33]
                ],
                'subnet': [(lab_credentials.get('ip_2454')),(lab_credentials.get('ip_1170'))]
            },
            '1': {
                'asn': 401,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 44,
                'neighbor': [
                    [self.sp2_wan0, 400, self.pr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '4141', 100, 44]
                ],
                'subnet': [(lab_credentials.get('ip_2627')), (lab_credentials.get('ip_1175'))]
            }
        }
        self.ospf_on_sp = {
            '1': {
                'ospf': 'enable',
                'router_id': self.sp2_wan0,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 60, 8860],
                'adv_sp_to_ospf': ['enable', 2, 61, 8861],
                'adv_local_to_ospf': ['enable', 2, 62, 8862],
                'interfaces': [
                    ['wan0', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        self.ospf_on_vr = {
            '1': {
                'process_id': 10,
                'router_id': self.vr2_ip,
                'redistribute': [
                    ['static', 20, 8830]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet2']
                ],
                'network': [
                    [(lab_credentials.get('ip_1176')), ('255.255.255.0'), 10]
                ],
                'subnet': [(lab_credentials.get('ip_2627')), (lab_credentials.get('ip_1181'))]
            }
        }
        self.ospf_setup = 1
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2b', self.sp1_wan0, self.sp2_wan0, 0],
            ['b2a', self.sp2_wan0, self.sp1_wan0, 1]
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
        # Test scenario table
        self.test_scenario_table = {
            # scenario: [VR1 Peer Type, VR1 Advertised X, SP1 learned X, SP2 learned X, VR2 Peer Type, VR2 learned X]
            # comment scenario 5 due to VXOA-48454
            '1': ['branch', 1, 1, 1, 'branch', 1]
        }
        # Expected Route X, Y
        self.exp_route_x = self.bgp_on_vr['0']['subnet'][0]
        self.exp_route_y = self.ospf_on_vr['1']['subnet'][0]
        # check if vxoa 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __createTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=20)
        # Create new ones
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
            for tn in self.tunnels:
                if tn[-1] == sp:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        ul_tn_cmd = 'sc sh tunnel summary | grep "Up -" | grep "10.12" | wc -l'
        for sp, sp_sess in enumerate(self.spsessions):
            self.step.genStep("Verify tunnels on appliance: %s" % self.sp_names[sp])
            applianceCliToShell(sp_sess)
            # We should have at least one underlay a2b/b2a with Oper is 'Up -'
            ol_ut_cnt = 0
            for num in range(1, 30):
                ol_ut_cnt = sp_sess.execute(ul_tn_cmd, timeout=60)
                if int(ol_ut_cnt) >= 1:
                    break
                time.sleep(15)
            assert_true(int(ol_ut_cnt) >= 1)
            applianceShellToCli(sp_sess)

    def __enableSubnetSharing(self, ss_st = 'enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (ss_st, self.sp_names[sp]))
            configSubnetsSharing(sess, ss_st)

            self.step.genStep("%s 'Automatically advertise local subnets' on %s" % (ss_st, self.sp_names[sp]))
            configLocalSubnetsSharing(sess, ss_st)

            if self.is_821x:
                set_flag = 'permit' if ss_st == 'enable' else 'deny'
                self.step.genStep("Redistribute routes to SD-WAN Fabric %s BGP on %s" % (set_flag, self.sp_names[sp]))
                # By CLI with custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:%s' % set_flag)
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')
            else:
                self.step.genStep("%s 'Redistribute BGP routes to Ecorg peers' on %s" % (ss_st, self.sp_names[sp]))
                sess.execute('system auto-subnet bgp-redistribute %s' % ss_st)

                self.step.genStep("%s 'Redistribute OSPF routes to Ecorg peers' on %s" % (ss_st, self.sp_names[sp]))
                sess.execute('system auto-subnet ospf-redistribute %s' % ss_st)

    def __configBGPOnVRs(self):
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

    def __configBGPOnSPs(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sp_bgp = self.bgp_on_sp[str(key)]
            self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configBGP(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

    def __configSubnetOnSPs(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sn = self.bgp_on_sp[str(key)]['subnet']
            nh = self.bgp_on_sp[str(key)]['neighbor'][0][0]
            for subnet in sn:
                self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                if self.is_821x:
                    self.spsessions[sp].execute('no subnet %s' % subnet)
                    time.sleep(5)
                    self.spsessions[sp].execute('subnet %s' % subnet)
                else:
                    if self.bgp_phase == 0:
                        self.spsessions[sp].execute('no subnet %s' % subnet)
                        time.sleep(5)
                        self.spsessions[sp].execute('subnet %s advertize enable' % subnet)
                    else:
                        self.spsessions[sp].execute('no subnet %s nexthop %s' % (subnet, nh))
                        time.sleep(5)
                        self.spsessions[sp].execute('subnet %s nexthop %s' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize enable' % (subnet, nh))
                        if not self.beyond_8173:
                            self.spsessions[sp].execute('subnet %s nexthop %s advertize-routing enable' % (subnet, nh))
                        else:
                            self.spsessions[sp].execute('subnet %s nexthop %s advertize-bgp enable' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize-ospf enable' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s dir any' % (subnet, nh))

    def __configOSPFOnVR(self):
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

    def __configOSPFOnSP(self):
        for key in self.ospf_on_sp:
            sp = int(key)
            sp_ospf = self.ospf_on_sp[str(key)]
            self.step.genStep("Config OSPF on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configOSPF(sp, self.spsessions[sp], sp_ospf)

    def __verifyOSPFStatus(self):
        for key in self.ospf_on_sp:
            sp = int(key)
            self.step.genStep("Verify OSPF on appliance: %s" % self.sp_names[sp])
            time.sleep(60)
            ospf_summary = self.spsessions[sp].execute('show ospf summary')
            ospf_enable = re.findall(r'OSPF Enabled\s+:\s+(.\w+)', ospf_summary, re.M)[0]
            ospf_state = re.findall(r'OSPF State\s+:\s+(.*\w+)', ospf_summary, re.M)[0]
            self.step.genStep("OSPF State: %s, Expected: Up/Unknown/ERROR-NO-MAP" % ospf_state)
            assert_true(ospf_state.strip() in ['Up', 'Unknown', 'ERROR-NO-MAP'])
            if ospf_enable == 'true':
                exp_nbr_state = 'Full'
                ospf_neighbors = self.spsessions[sp].execute('show ospf neighbors')
                ospf_nbr_state = re.findall(r'Neighbor Operation Status\s+:\s+(.\w+)', ospf_neighbors, re.M)[0]
                self.step.genStep("OSPF Neighbors State: %s, Expected: %s" % (ospf_nbr_state, exp_nbr_state))
                assert_equal(ospf_nbr_state, exp_nbr_state)

    def __exchangeWaitTime(self, wait_time=30):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def __verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            for key in self.bgp_on_sp:
                sp = str(key)
                self.step.genStep("Verify BGP state on appliance: %s" % self.sp_names[int(sp)])
                for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[int(sp)], nbr[0], exp_status)
                    assert_true(ret)

    def __verifyTestScenarios(self):
        self.step.genStep("Configure BGP/OSPF between SP2 & VR2 (redistribute connected say route Y)")
        self.__verifyVR2AdvertisedRouteY(1)

        self.step.genStep("SP2 will learn two duplicate routes Y")
        self.__verifySP2OSPFLearnedRouteY(1)
        self.__verifySP2BGPLearnedRouteY(1)

        self.step.genStep("Get default Admin Distance settings")
        ret_ad = applianceGetBySp(RestURL.ADMIN_DISTANCE, self.sps[1])
        self.step.genInfo(ret_ad)
        if int(ret_ad['ospf']) <= int(ret_ad['ebgp']):
            is_best_route_from = 'OSPF'
            self.step.genStep("SP2 will learn OSPF route Y as best route and subnet shared with SP1 type as OSPF.")
            self.__verifySP1LearnedRouteY(1, 'OSPF')
        else:
            is_best_route_from = 'BGP'
            self.step.genStep("SP2 will learn BGP route Y as best route and subnet shared with SP1 type as EBGP.")
            self.__verifySP1LearnedRouteY(1, 'BGP')

        self.step.genStep("SP1 should redistribute remote %s route Y to local BGP." % is_best_route_from)
        self.step.genStep("VR1 will learn route Y in BGP routing table.")
        self.__verifyVR1BGPLearnedRouteY(1)

    def __verifyVR2AdvertisedRouteY(self, exp_y_cnt=1):
        self.step.genStep("Verify VR2 advertised route Y: %s, exp_y_cnt: %s" % (self.exp_route_y, exp_y_cnt))
        act_y_cnt = 0
        for num in range(1, 31):
            ret2 = self.vrs[1]['vr_sess'].execute("sh ip route static | include %s" % self.exp_route_y)
            act_y_cnt = int(str(ret2).count(self.exp_route_y))
            if act_y_cnt == exp_y_cnt:
                self.step.genInfo(ret2)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_y: %s, exp_y_cnt: %s, act_y_cnt: %s" % (self.exp_route_y, exp_y_cnt, act_y_cnt))
        assert_equal(int(act_y_cnt), exp_y_cnt)

    def __verifySP2OSPFLearnedRouteY(self, exp_y_cnt=1):
        self.step.genStep("Verify SP2 OSPF-Learned route Y: %s, exp_y_cnt: %s" % (self.exp_route_y, exp_y_cnt))
        act_y_cnt = 0
        cmd_on_sp2 = "sc sh subnet | grep 'OSPF,%s' | grep '%s' | wc -l" % (self.vr2_ip, self.exp_route_y)
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 31):
            act_y_cnt = self.spsessions[1].execute(cmd_on_sp2)
            if int(act_y_cnt) == exp_y_cnt:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("route_y: %s, exp_y_cnt: %s, act_y_cnt: %s" % (self.exp_route_y, exp_y_cnt, act_y_cnt))
        assert_equal(int(act_y_cnt), exp_y_cnt)

    def __verifySP2BGPLearnedRouteY(self, exp_y_cnt=1):
        self.step.genStep("Verify SP2 BGP-Learned route Y: %s, exp_y_cnt: %s" % (self.exp_route_y, exp_y_cnt))
        act_y_cnt = 0
        cmd_on_sp2 = "sc sh subnet | grep 'BGP,%s' | grep '%s' | wc -l" % (self.vr2_ip, self.exp_route_y)
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 31):
            act_y_cnt = self.spsessions[1].execute(cmd_on_sp2)
            if int(act_y_cnt) == exp_y_cnt:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("route_y: %s, exp_y_cnt: %s, act_y_cnt: %s" % (self.exp_route_y, exp_y_cnt, act_y_cnt))
        assert_equal(int(act_y_cnt), exp_y_cnt)

    def __verifySP1LearnedRouteY(self, exp_y_cnt=1, exp_y_type='OSPF'):
        self.step.genStep("Verify SP1 OSPF-Learned route Y: %s, exp_y_cnt: %s" % (self.exp_route_y, exp_y_cnt))
        act_y_cnt = 0
        best_y_type = 'LRN_SPS,%s,LRN_%s' % (self.sp2_wan0, exp_y_type)
        cmd_on_sp1 = "sc sh subnet | grep '%s' | grep '%s' | wc -l" % (best_y_type, self.exp_route_y)
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 31):
            act_y_cnt = self.spsessions[0].execute(cmd_on_sp1)
            if int(act_y_cnt) == exp_y_cnt:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("route_y: %s, exp_y_cnt: %s, act_y_cnt: %s" % (self.exp_route_y, exp_y_cnt, act_y_cnt))
        assert_equal(int(act_y_cnt), exp_y_cnt)

    def __verifyVR1BGPLearnedRouteY(self, exp_y_cnt=1):
        self.step.genStep("Verify VR1 learned route Y: %s, exp_y_cnt: %s" % (self.exp_route_y, exp_y_cnt))
        act_y_cnt = 0
        for num in range(1, 31):
            ret1 = self.vrs[0]['vr_sess'].execute("sh ip bgp neighbors %s routes | tee /append -" % self.sp1_wan0)
            act_y_cnt = int(str(ret1).count(self.exp_route_y))
            if act_y_cnt == exp_y_cnt:
                self.step.genInfo(ret1)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_y: %s, exp_y_cnt: %s, act_y_cnt: %s" % (self.exp_route_y, exp_y_cnt, act_y_cnt))
        assert_equal(int(act_y_cnt), exp_y_cnt)

    def test_BGP_Improve_Coverage_TC_14(self):
        self.__enableSubnetSharing()
        self.__configSubnetOnSPs()
        self.__createTunnels()

        self.__configBGPOnVRs()
        self.__configBGPOnSPs()

        self.__configOSPFOnVR()
        self.__configOSPFOnSP()

        self.__exchangeWaitTime(60 if self.is_821x else 30)

        self.__verifyBGPStatus()
        self.__verifyOSPFStatus()

        self.__verifyTestScenarios()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=20)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('ospf disable')
                sess.execute('wr m')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)