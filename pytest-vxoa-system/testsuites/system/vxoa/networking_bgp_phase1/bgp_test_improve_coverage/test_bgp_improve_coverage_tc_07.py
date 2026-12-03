import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.test_bgp_on_autop,
    pytest.mark.Test_BGP_Improve_Coverage_TC_7
]
class Test_BGP_Improve_Coverage_TC_7(TestCase):
    """
    VXOA-48543: BGP Test cases to improve automation coverage - TC7;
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
                    [self.vr1_ip, 300, 'enable', 0, 'branch', 511, self.pr_pwd, 'enable', 100, 0, 30, 90, 33]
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
                'asn': 300,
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
                'metric': 88,
                'neighbor': [
                    [self.sp2_wan0, 400, self.pr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '4141', 100, 88]
                ],
                'subnet': [(lab_credentials.get('ip_2627')),(lab_credentials.get('ip_1181'))]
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
        # Expected Route X
        self.exp_route_x = self.bgp_on_vr['0']['subnet'][0]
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
                self.step.genStep(
                    "%s 'Redistribute BGP routes to Ecorg peers' on %s" % (ss_st, self.sp_names[sp]))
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

    def __verifyTestScenarios(self):
        self.step.genStep("Repeat test cases 1 to 6 in Scenario-1 (Branch-Branch) with IBGP:")
        self.step.genStep("R1 Cisco----IBGP----SP1----subnet-sharing----SP2----EBGP----R2 Cisco")

        self.step.genStep("Verify TC1")
        self.__verifyTC1()

        self.step.genStep("Verify TC2")
        self.__verifyTC2()

        self.step.genStep("Verify TC3")
        self.__verifyTC3()

        self.step.genStep("Verify TC4")
        self.__verifyTC4()

        self.step.genStep("Verify TC5")
        self.__verifyTC5()

        self.step.genStep("Verify TC6")
        self.__verifyTC6()

    def __verifyTC1(self):
        self.step.genStep("a.Route X (advertised by VR1) should be learnt")
        # <redacted-ip>/32    <redacted-ip> (resolved from <redacted-ip>)
        if self.is_821x:
            self.spsessions[0].execute(('subnet ' + lab_credentials.get('ip_0570') + '/24 nexthop ' + lab_credentials.get('ip_1173') + ' advertize enable'))
        else:
            self.spsessions[0].execute(('subnet ' + lab_credentials.get('ip_0570') + '/24 nexthop ' + lab_credentials.get('ip_1173')))
        self.spsessions[0].execute('wr m')
        self.__exchangeWaitTime(60 if self.is_821x else 30)
        self.__verifyBGPStatus()
        self.__verifyVR1AdvertisedRouteX(1)
        self.__verifySP1BGPLearnedRouteX(1)
        self.__verifySP2BGPLearnedRouteX(1)
        self.__verifyVR2BGPLearnedRouteX(1)
        self.__verifyRouteXOnSP2()
        self.__verifyRouteXOnVR2()

    def __verifyTC2(self):
        self.step.genStep("Reset BGP (clear ip bgp *) on VR1")
        self.vrs[0]['vr_sess'].execute('clear ip bgp *')
        time.sleep(5)

        self.step.genStep("Check route table on SP1 , SP2 and VR2, Route-X should be removed")
        self.__verifyVR1AdvertisedRouteX(0)
        self.__verifySP1BGPLearnedRouteX(0)
        self.__verifySP2BGPLearnedRouteX(0)
        self.__verifyVR2BGPLearnedRouteX(0)

        self.step.genStep("Route-X should be added back once BGP session is UP")
        self.__exchangeWaitTime(60 if self.is_821x else 30)
        self.__verifyBGPStatus()
        self.__verifyVR1AdvertisedRouteX(1)
        self.__verifySP1BGPLearnedRouteX(1)
        self.__verifySP2BGPLearnedRouteX(1)
        self.__verifyVR2BGPLearnedRouteX(1)

    def __verifyTC3(self):
        self.step.genStep("Stop VR1 advertise Route X")
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')
        self.vrs[0]['vr_sess'].execute('router bgp %s' % self.bgp_on_vr['0']['asn'])
        self.vrs[0]['vr_sess'].execute('no redistribute static')
        self.vrs[0]['vr_sess'].execute('redistribute connected')
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write')
        time.sleep(15)

        self.step.genStep("Check route table on SP1 , SP2 and VR2, Route-X should be removed")
        self.__verifyVR1AdvertisedRouteX(0)
        self.__verifySP1BGPLearnedRouteX(0)
        self.__verifySP2BGPLearnedRouteX(0)
        self.__verifyVR2BGPLearnedRouteX(0)

        self.step.genStep("Start VR1 advertise Route X again")
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')
        self.vrs[0]['vr_sess'].execute('router bgp %s' % self.bgp_on_vr['0']['asn'])
        self.vrs[0]['vr_sess'].execute('no redistribute connected')
        self.vrs[0]['vr_sess'].execute('redistribute static')
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write')
        time.sleep(15)

        self.step.genStep("Route-X should be added back once BGP session is UP")
        self.__exchangeWaitTime(60 if self.is_821x else 30)
        self.__verifyBGPStatus()
        self.__verifyVR1AdvertisedRouteX(1)
        self.__verifySP1BGPLearnedRouteX(1)
        self.__verifySP2BGPLearnedRouteX(1)
        self.__verifyVR2BGPLearnedRouteX(1)

    def __verifyTC4(self):
        self.step.genStep(("VR1 create 50 loopback interfaces: " + lab_credentials.get('ip_2967') + "/32, " + lab_credentials.get('ip_2968') + "/32, ..., " + lab_credentials.get('ip_2969') + "/32"))
        self.step.genStep("VR1 then redistribute connected")
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')
        for num in range(1, 51):
            self.vrs[0]['vr_sess'].execute('no interface Loopback%d' % num)
            self.vrs[0]['vr_sess'].execute('interface Loopback%d' % num)
            self.vrs[0]['vr_sess'].execute(('ip address 188.%d.1.1 255.255.255.255') % num)
            self.vrs[0]['vr_sess'].execute('exit')
        self.vrs[0]['vr_sess'].execute('router bgp %s' % self.bgp_on_vr['0']['asn'])
        self.vrs[0]['vr_sess'].execute('redistribute connected')
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write')
        time.sleep(15)
        ret = self.vrs[0]['vr_sess'].execute('sh run | include interface Loopback')
        self.step.genInfo(ret)

        self.step.genStep("Check route table on SP1, SP2 and VR2, 50 loopback interfaces(188.*.1.1) should be added")
        self.exp_route_x = '188.*.1.1'
        self.__verifyVR1AdvertisedRouteX(50)
        self.__verifySP1BGPLearnedRouteX(50)
        self.__verifySP2BGPLearnedRouteX(50)
        self.__verifyVR2BGPLearnedRouteX(50)

    def __verifyTC5(self):
        self.step.genStep("Use prefix or route filtering on VR1")
        self.step.genStep("access list are used for traffic filtering and prefix list is used for route filtering")
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')

        self.vrs[0]['vr_sess'].execute(('no ip route ' + lab_credentials.get('ip_2711') + ' 255.255.255.0 ' + lab_credentials.get('ip_1170')))
        self.vrs[0]['vr_sess'].execute(('ip route ' + lab_credentials.get('ip_2711') + ' 255.255.255.0 ' + lab_credentials.get('ip_1170')))

        self.vrs[0]['vr_sess'].execute('no access-list 99')
        self.vrs[0]['vr_sess'].execute('no ip prefix-list HJR')
        self.vrs[0]['vr_sess'].execute('ip prefix-list HJR seq 10 deny %s/32' % self.exp_route_x)
        self.vrs[0]['vr_sess'].execute(('ip prefix-list HJR seq 20 permit ' + lab_credentials.get('ip_2711') + '/24'))

        # We already have access-list 99 out, prefix-list and access-list can not co-exist in one route-map sequence.
        self.vrs[0]['vr_sess'].execute('route-map %s permit 10' % self.bgp_on_vr['0']['route-map'][0][0])
        self.vrs[0]['vr_sess'].execute('no match ip address 99')
        self.vrs[0]['vr_sess'].execute('match ip address prefix-list HJR')
        self.vrs[0]['vr_sess'].execute('exit')

        self.vrs[0]['vr_sess'].execute('router bgp %s' % self.bgp_on_vr['0']['asn'])
        self.vrs[0]['vr_sess'].execute('no distribute-list 99 out')
        self.vrs[0]['vr_sess'].execute('end')

        self.vrs[0]['vr_sess'].execute('write')
        self.vrs[0]['vr_sess'].execute('clear ip bgp *')
        time.sleep(15)
        ret = self.vrs[0]['vr_sess'].execute('sh run | include prefix-list')
        self.step.genInfo(ret)
        ret = self.vrs[0]['vr_sess'].execute('sh run | sec router bgp')
        self.step.genInfo(ret)
        ret = self.vrs[0]['vr_sess'].execute('sh run | i ip route')
        self.step.genInfo(ret)

        self.__exchangeWaitTime(30)
        self.__verifyBGPStatus(0, self.vr1_ip)

        self.step.genStep("Check route table on SP1, SP2 and VR2, Route %s/32 should be removed" % self.exp_route_x)
        self.__verifyVR1AdvertisedRouteX(0)
        self.__verifySP1BGPLearnedRouteX(0)
        self.__verifySP2BGPLearnedRouteX(0)
        self.__verifyVR2BGPLearnedRouteX(0)

        self.exp_route_x = (lab_credentials.get('ip_2711'))
        self.step.genStep("Check route table on SP1, SP2 and VR2, Route %s/32 should be added" % self.exp_route_x)
        self.__verifyVR1AdvertisedRouteX(1)
        self.__verifySP1BGPLearnedRouteX(1)
        self.__verifySP2BGPLearnedRouteX(1)
        self.__verifyVR2BGPLearnedRouteX(1)

    def __verifyTC6(self):
        self.step.genStep(("Use command 'aggregate-address " + lab_credentials.get('ip_2966') + " 255.0.0.0 summary-only' on VR1"))
        self.step.genStep("VR1 then redistribute connected with single aggregate-route.")
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')
        self.vrs[0]['vr_sess'].execute('route-map %s permit 10' % self.bgp_on_vr['0']['route-map'][0][0])
        self.vrs[0]['vr_sess'].execute('no match ip address 99')
        self.vrs[0]['vr_sess'].execute('no match ip address prefix-list HJR')
        self.vrs[0]['vr_sess'].execute('exit')
        self.vrs[0]['vr_sess'].execute('router bgp %s' % self.bgp_on_vr['0']['asn'])
        self.vrs[0]['vr_sess'].execute('redistribute connected')
        self.vrs[0]['vr_sess'].execute(('aggregate-address ' + lab_credentials.get('ip_2966') + ' 255.0.0.0 summary-only'))
        self.vrs[0]['vr_sess'].execute(('no neighbor ' + lab_credentials.get('ip_1172') + ' prefix-list HJR out'))
        self.vrs[0]['vr_sess'].execute(('neighbor ' + lab_credentials.get('ip_1172') + ' route-map HJR out'))
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write')
        self.vrs[0]['vr_sess'].execute('clear ip bgp *')
        time.sleep(15)
        ret = self.vrs[0]['vr_sess'].execute('sh run | s router bgp')
        self.step.genInfo(ret)

        self.__exchangeWaitTime(30)
        self.__verifyBGPStatus(0, self.vr1_ip)

        self.step.genStep("Verify SP learn and advertise single aggregate-route.")

        self.exp_route_x = (lab_credentials.get('ip_2966') + '/8')
        self.step.genStep("Check route table on SP1, SP2 and VR2, Route %s/32 should be added" % self.exp_route_x)
        self.__verifyVR1AdvertisedRouteX(1)
        self.__verifySP1BGPLearnedRouteX(1)
        self.__verifySP2BGPLearnedRouteX(1)
        self.__verifyVR2BGPLearnedRouteX(1)

    def __verifyVR1AdvertisedRouteX(self, exp_x_cnt=1):
        adv_x = self.exp_route_x
        if '.*' in self.exp_route_x:
            adv_x = self.exp_route_x.split('*')[0]
        self.step.genStep("Verify VR1 advertised route X: %s, exp_x_cnt: %s" % (adv_x, exp_x_cnt))
        act_x_cnt = 0
        cmd_on_vr1 = "sh ip bgp neighbors %s advertised-routes | tee /append -" % self.sp1_wan0
        for num in range(1, 31):
            ret1 = self.vrs[0]['vr_sess'].execute(cmd_on_vr1)
            act_x_cnt = int(str(ret1).count(adv_x))
            if act_x_cnt >= exp_x_cnt:
                self.step.genInfo(ret1)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (adv_x, exp_x_cnt, act_x_cnt))
        assert_true(int(act_x_cnt) >= exp_x_cnt)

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
        adv_x = self.exp_route_x
        if '.*' in self.exp_route_x:
            adv_x = self.exp_route_x.split('*')[0]
        self.step.genStep("Verify VR2 learned route X: %s, exp_x_cnt: %s" % (adv_x, exp_x_cnt))
        act_x_cnt = 0
        cmd_on_vr2 = "sh ip bgp neighbors %s routes | tee /append -" % self.sp2_wan0
        for num in range(1, 31):
            ret2 = self.vrs[1]['vr_sess'].execute(cmd_on_vr2)
            act_x_cnt = int(str(ret2).count(adv_x))
            if act_x_cnt >= exp_x_cnt:
                self.step.genInfo(ret2)
                break
            else:
                time.sleep(10)
        self.step.genInfo("route_x: %s, exp_x_cnt: %s, act_x_cnt: %s" % (adv_x, exp_x_cnt, act_x_cnt))
        assert_true(int(act_x_cnt) >= exp_x_cnt)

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
        self.step.genStep("IBGP not pass the as-path")
        # exp_as = self.bgp_on_vr['0']['asn']
        # act_as = int(output.strip().split()[5])
        # assert_equal(exp_as, act_as)
        assert_equal(output.strip().split()[5], 'N/A')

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

    def test_BGP_Improve_Coverage_TC_7(self):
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