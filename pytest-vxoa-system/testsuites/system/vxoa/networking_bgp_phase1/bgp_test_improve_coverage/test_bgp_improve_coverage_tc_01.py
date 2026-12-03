import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.test_bgp_on_autop,
    pytest.mark.Test_BGP_Improve_Coverage_TC_1
]
class Test_BGP_Improve_Coverage_TC_1(TestCase):
    """
    VXOA-48496: BGP Test cases to improve automation coverage - TC1;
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
                    [self.vr2_ip, 401, 'enable', 0, 'branch', 511, self.pr_pwd, 'enable', 100, 0, 30, 90, 88]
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
                    ['HJR', '3131', '', 100, 33]
                ],
                'subnet': [(lab_credentials.get('ip_2454')), (lab_credentials.get('ip_1182'))]
            },
            '1': {
                'asn': 401,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 88,
                'neighbor': [
                    [self.sp2_wan0, 400, self.pr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '4141', '', 100, 88]
                ],
                'subnet': [(lab_credentials.get('ip_2627')),(lab_credentials.get('ip_1185'))]
            }
        }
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
            '1': ['branch', 1, 1, 1, 'branch', 1],
            '2': ['branch', 1, 1, 1, 'branch-transit', 1],
            '3': ['branch', 1, 1, 1, 'pe-router', 0],
            '4': ['branch-transit', 1, 1, 1, 'branch', 1],
            '5': ['branch-transit', 1, 1, 1, 'branch-transit', 0],
            '6': ['branch-transit', 1, 1, 1, 'pe-router', 0],
            '7': ['pe-router', 1, 1, 0, 'branch', 0],
            '8': ['pe-router', 1, 1, 0, 'branch-transit', 0],
            '9': ['pe-router', 1, 1, 0, 'pe-router', 0]
        }
        # Expected Route X
        self.exp_route_x = self.bgp_on_vr['0']['subnet'][0]
        # check if vxoa 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        if self.is_821x:
            self.test_scenario_table = {
                # scenario: [VR1 Peer Type, VR1 Advertised X, SP1 learned X, SP2 learned X, VR2 Peer Type, VR2 learned X]
                '1': ['branch', 1, 1, 1, 'branch', 1],
                '2': ['branch', 1, 1, 1, 'pe-router', 0],
                '3': ['pe-router', 1, 1, 1, 'branch', 1],
                '4': ['pe-router', 1, 1, 1, 'pe-router', 0]
            }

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
        # # Tunnels are created and up/active
        # for sp, sess in enumerate(self.spsessions):
        #     exp_count = self.tunnels_count[sp]
        #     self.step.genStep("Verify %s tunnels are created and up on %s." % (exp_count, self.sp_names[sp]))
        #     count = 0
        #     for j in range(30):
        #         response = sess.execute("show tunnel summary")
        #         count = response.count("Up -")
        #         self.step.genInfo("%s tunnels are created and up" % count)
        #         if count == exp_count:
        #             break
        #         time.sleep(10)
        #     assert_equal(count, exp_count)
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

    def __enableSubnetSharing(self, ss_st='enable'):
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

    def __exchangeWaitTime(self, wait_time=30):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def __verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            for sp, name in enumerate(self.sp_names):
                self.step.genStep("Verify BGP state on appliance: %s" % name)
                for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], exp_status)
                    assert_true(ret)

    def __configNeighborOutboundRules(self, sp_idx, nbr_ip, nbr_type, nbr_exp_map):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        permit_proto_list = self.BGPCli.getPermitProtoByExportMap(nbr_type, nbr_exp_map)
        rt_map_out = 'bgp_%s_out' % str(nbr_ip).replace('.', '')
        # remove old rules
        rtmap_outbound[str(rt_map_out)]["prio"] = {}
        # add new rules
        for num, rule_proto in enumerate(permit_proto_list):
            rule_pri = (num + 1) * 10
            rtmap_outbound[str(rt_map_out)]["prio"][str(rule_pri)] = {
                "gms_marked": False, "enabled": True, "comment": "",
                "match": {"src_proto": str(rule_proto)},
                "set": {
                    "action": "permit"
                }
            }
        self.step.genInfo("rtmap_outbound: %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
        self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        self.spsessions[int(sp_idx)].execute('bgp neighbor %s route-map %s outbound' % (nbr_ip, rt_map_out))

    def __verifyTestScenarios(self):
        self.step.genStep("a.Route X (advertised by VR1) should be learnt as per table for different scenarios")
        ts_asc = sorted(list({int(k) for k in sorted(self.test_scenario_table)}))
        for key in ts_asc:
            self.step.genStep("Test scenario %s: %s" % (key, self.test_scenario_table[str(key)]))
            vr1_pr_t = self.test_scenario_table[str(key)][0]
            vr1_ad_x = self.test_scenario_table[str(key)][1]
            sp1_ld_x = self.test_scenario_table[str(key)][2]
            sp2_ld_x = self.test_scenario_table[str(key)][3]
            vr2_pr_t = self.test_scenario_table[str(key)][4]
            vr2_ld_x = self.test_scenario_table[str(key)][5]

            if self.is_821x:
                self.step.genStep("Set VR1 bgp peer type to be: %s" % vr1_pr_t)
                vr1_map = self.pr_export_map[str(vr1_pr_t)]
                self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_ip)
                self.__configNeighborOutboundRules(0, self.vr1_ip, vr1_pr_t, vr1_map)
                self.spsessions[0].execute('bgp neighbor %s enable' % self.vr1_ip)
                self.spsessions[0].execute('wr m')
                time.sleep(10)

                self.step.genStep("Set VR2 bgp peer type to be: %s" % vr2_pr_t)
                vr2_map = self.pr_export_map[str(vr2_pr_t)]
                self.spsessions[1].execute('bgp neighbor %s disable' % self.vr2_ip)
                self.__configNeighborOutboundRules(1, self.vr2_ip, vr2_pr_t, vr2_map)
                self.spsessions[1].execute('bgp neighbor %s enable' % self.vr2_ip)
                self.spsessions[1].execute('wr m')
                time.sleep(10)
            else:
                self.step.genStep("Set VR1 bgp peer type to be: %s" % vr1_pr_t)
                vr1_asn = self.bgp_on_vr['0']['asn']
                vr1_map = self.pr_export_map[str(vr1_pr_t)]
                self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_ip)
                self.spsessions[0].execute('bgp neighbor %s remote-as %s %s' % (self.vr1_ip, vr1_asn, vr1_pr_t))
                self.spsessions[0].execute('bgp neighbor %s export-map %s' % (self.vr1_ip, vr1_map))
                self.spsessions[0].execute('bgp neighbor %s enable' % self.vr1_ip)
                self.spsessions[0].execute('wr m')
                time.sleep(10)

                self.step.genStep("Set VR2 bgp peer type to be: %s" % vr2_pr_t)
                vr2_asn = self.bgp_on_vr['1']['asn']
                vr2_map = self.pr_export_map[str(vr2_pr_t)]
                self.spsessions[1].execute('bgp neighbor %s disable' % self.vr2_ip)
                self.spsessions[1].execute('bgp neighbor %s remote-as %s %s' % (self.vr2_ip, vr2_asn, vr2_pr_t))
                self.spsessions[1].execute('bgp neighbor %s export-map %s' % (self.vr2_ip, vr2_map))
                self.spsessions[1].execute('bgp neighbor %s enable' % self.vr2_ip)
                self.spsessions[1].execute('wr m')
                time.sleep(10)

            for sp, sess in enumerate(self.spsessions):
                sess.execute('bgp disable')
                time.sleep(15)
                sess.execute('bgp enable')
                time.sleep(15)

            self.__exchangeWaitTime(60 if self.is_821x else 30)
            self.__verifyBGPStatus()

            self.__verifyVR1AdvertisedRouteX(vr1_ad_x)
            self.__verifySP1BGPLearnedRouteX(sp1_ld_x)
            self.__verifySP2BGPLearnedRouteX(sp2_ld_x)
            self.__verifyVR2BGPLearnedRouteX(vr2_ld_x)

            if int(key) == 1:
                self.__verifyRouteXOnSP2()
                self.__verifyRouteXOnVR2()

    def __verifyVR1AdvertisedRouteX(self, exp_x_cnt=1):
        self.step.genStep("Verify VR1 advertised route X: %s, exp_x_cnt: %s" % (self.exp_route_x, exp_x_cnt))
        vr1_cmd = "sh ip bgp neighbors %s advertised-routes | tee /append -" % self.sp1_wan0
        act_x_cnt = 0
        for num in range(1, 31):
            ret1 = self.vrs[0]['vr_sess'].execute(vr1_cmd)
            act_x_cnt = int(str(ret1).count(str(self.exp_route_x)))
            if act_x_cnt == exp_x_cnt:
                self.step.genInfo(ret1)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (self.exp_route_x, exp_x_cnt, act_x_cnt))
        assert_equal(int(act_x_cnt), exp_x_cnt)

    def __verifySP1BGPLearnedRouteX(self, exp_x_cnt=1):
        self.step.genStep("Verify SP1 BGP-Learned route X: %s, exp_x_cnt: %s" % (self.exp_route_x, exp_x_cnt))
        act_x_cnt = 0
        cmd_on_sp1 = "sc sh subnet bgp | grep '%s ADV' | grep '%s' | wc -l" % (self.vr1_ip, self.exp_route_x)
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 31):
            act_x_cnt = self.spsessions[0].execute(cmd_on_sp1)
            if int(act_x_cnt) == exp_x_cnt:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (self.exp_route_x, exp_x_cnt, act_x_cnt))
        assert_equal(int(act_x_cnt), exp_x_cnt)

    def __verifySP2BGPLearnedRouteX(self, exp_x_cnt=1):
        self.step.genStep("Verify SP2 BGP-Learned route X: %s, exp_x_cnt: %s" % (self.exp_route_x, exp_x_cnt))
        act_x_cnt = 0
        cmd_on_sp2 = "sc sh subnet bgp | grep 'LRN_SPS,%s' | grep '%s' | wc -l" % (self.sp1_wan0, self.exp_route_x)
        applianceCliToShell(self.spsessions[1])
        for num in range(1, 31):
            act_x_cnt = self.spsessions[1].execute(cmd_on_sp2)
            if int(act_x_cnt) == exp_x_cnt:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (self.exp_route_x, exp_x_cnt, act_x_cnt))
        assert_equal(int(act_x_cnt), exp_x_cnt)

    def __verifyVR2BGPLearnedRouteX(self, exp_x_cnt=1):
        self.step.genStep("Verify VR2 learned route X: %s, exp_x_cnt: %s" % (self.exp_route_x, exp_x_cnt))
        vr2_cmd = "sh ip bgp neighbors %s routes | tee /append -" % self.sp2_wan0
        act_x_cnt = 0
        for num in range(1, 31):
            ret2 = self.vrs[1]['vr_sess'].execute(vr2_cmd)
            act_x_cnt = str(ret2).count(str(self.exp_route_x))
            if int(act_x_cnt) == exp_x_cnt:
                self.step.genInfo(ret2)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (self.exp_route_x, exp_x_cnt, act_x_cnt))
        assert_equal(int(act_x_cnt), exp_x_cnt)

    def __verifyRouteXOnSP2(self):
        cmd_on_sp2 = "sc sh subnet bgp | grep '%s'" % self.exp_route_x
        applianceCliToShell(self.spsessions[1])
        output = self.spsessions[1].execute(cmd_on_sp2)
        for num in range(1, 31):
            output = self.spsessions[1].execute(cmd_on_sp2)
            if len(output) > 0:
                break
            else:
                time.sleep(10)
        # <redacted-ip>/32 33 632102 0 0:3333 103 LRN_SPS,<redacted-ip>,LRN_BGP/EBGP ADV_OSPF,ADV_BGP
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("cmd: %s, output: %s" % (cmd_on_sp2, output))

        self.step.genStep("b.Type field should be not blank and should show peer learnt from or peer IP")
        exp_tf = 'LRN_SPS,%s,LRN_BGP' % self.sp1_wan0
        assert_true(exp_tf in output.strip())

        self.step.genStep("c.It should show correct AS numbers in additional info when applicable")
        exp_as = self.bgp_on_vr['0']['asn']
        act_as = output.strip().split()
        assert_true(str(exp_as) in str(act_as))

        self.step.genStep("d.It should have correct Admin distance and metric in Metric field")
        exp_med = self.bgp_on_vr['0']['metric']
        act_med = int(output.strip().split()[1])
        assert_equal(exp_med, act_med)

    def __verifyRouteXOnVR2(self):
        self.step.genStep("e.Check metric and next hop for routes learned on VR2")
        cmd_on_vr2 = "sh ip route bgp | include %s" % self.exp_route_x
        self.vrs[1]['vr_sess'].execute('')
        output = self.vrs[1]['vr_sess'].execute(cmd_on_vr2)
        # B <redacted-ip> [20/33] via <redacted-ip>, 00:53:58
        self.step.genInfo("cmd: %s, output: %s" % (cmd_on_vr2, output))
        exp_metric = '/%s]' % self.bgp_on_vr['0']['metric']
        assert_true(exp_metric in output)
        exp_nh = 'via %s' % self.sp2_wan0
        assert_true(exp_nh in output)

    def test_BGP_Improve_Coverage_TC_1(self):
        self.__enableSubnetSharing()
        self.__createTunnels()
        self.__configBGPOnVRs()
        self.__configBGPOnSPs()
        self.__configSubnetOnSPs()
        self.__exchangeWaitTime(60 if self.is_821x else 30)
        self.__verifyBGPStatus()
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
                sess.execute('wr m')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)