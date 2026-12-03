import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44874
]
class Test_BGP_Bug_Fixed_44874(TestCase):
    """
    VXOA-45193: Duplicate routes learned via subnet sharing may result in erroneous BGP community information
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['Site2-ECV', 'Site2-ECV2', 'DC-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR8-Site2', 'VR7-Site2', 'VR2-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.e2_wan0 = self.tb_params['site2-ecv2-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.e2_wan1 = self.tb_params['site2-ecv2-wan1-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.vr7_g2 = self.tb_params['VR7-G2']
        self.vr8_g1 = self.tb_params['VR8-G1']
        self.vr2_g2 = self.tb_params['VR2-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on Site2-ECV
        self.s2_bgp_enable = 'enable'
        self.s2_bgp_asn = 200
        self.s2_bgp_router_ip = self.s2_wan0
        self.s2_bgp_redistribute = 'enable'
        # BGP config on Site2-ECV2
        self.e2_bgp_enable = 'enable'
        self.e2_bgp_asn = 220
        self.e2_bgp_router_ip = self.e2_wan0
        self.e2_bgp_redistribute = 'enable'
        # BGP config on DC-ECV
        self.dc_bgp_enable = 'enable'
        self.dc_bgp_asn = 100
        self.dc_bgp_router_ip = self.dc_wan0
        self.dc_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.s2_bgp_enable, self.s2_bgp_asn, self.s2_bgp_router_ip, self.s2_bgp_redistribute],
            [self.e2_bgp_enable, self.e2_bgp_asn, self.e2_bgp_router_ip, self.e2_bgp_redistribute],
            [self.dc_bgp_enable, self.dc_bgp_asn, self.dc_bgp_router_ip, self.dc_bgp_redistribute]
        ]
        # BGP Branch peer on Site2-EVC lan0 to VR8 G1
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_med = 0
        self.vr8_type = 'Branch'
        self.vr8_export = 4294967295
        self.vr8_pwd = genRandomChar("alphabet", 8)
        # BGP Branch peer on Site2-EVC2 wan1 to VR7 G2
        self.vr7_ip = self.vr7_g2
        self.vr7_asn = 207
        self.vr7_import = 'enable'
        self.vr7_med = 0
        self.vr7_type = 'Branch'
        self.vr7_export = 4294967295
        self.vr7_pwd = genRandomChar("alphabet", 8)
        # BGP Branch peer on DC-EVC wan1 to VR2 G2
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_med = 0
        self.vr2_type = 'Branch'
        self.vr2_export = 4294967295
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_on_sp = [
            [[self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_med, self.vr8_type, self.vr8_export, self.vr8_pwd]],
            [[self.vr7_ip, self.vr7_asn, self.vr7_import, self.vr7_med, self.vr7_type, self.vr7_export, self.vr7_pwd]],
            [[self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_med, self.vr2_type, self.vr2_export, self.vr2_pwd]]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_0231')), (lab_credentials.get('ip_2432'))]
        self.vr_metric = [78, 77]
        self.expected_subnet = '%s/32' % self.vr_static_routes[0]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr8_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': self.vr_metric[0],
                'neighbor': [
                    [self.s2_lan0, self.s2_bgp_asn, self.vr8_pwd, 180, 540, 0]
                ],
                'subnet': [self.vr_static_routes[0], (lab_credentials.get('ip_0919'))]
            },
            '1': {
                'asn': self.vr7_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': self.vr_metric[1],
                'neighbor': [
                    [self.e2_wan1, self.e2_bgp_asn, self.vr7_pwd, 180, 540, 0]
                ],
                'subnet': [self.vr_static_routes[0], (lab_credentials.get('ip_0919'))]
            },
            '2': {
                'asn': self.vr2_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 72,
                'neighbor': [
                    [self.dc_wan1, self.dc_bgp_asn, self.vr2_pwd, 180, 540, 0]
                ],
                'subnet': [self.vr_static_routes[1], (lab_credentials.get('ip_0908'))]
            }
        }
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['s2_dc', self.s2_wan0, self.dc_wan0, 0],
            ['e2_dc', self.e2_wan0, self.dc_wan0, 1],
            ['dc_s2', self.dc_wan0, self.s2_wan0, 2],
            ['dc_e2', self.dc_wan0, self.e2_wan0, 2]
        ]
        self.tunnels_count = [1, 1, 2]
        # community
        self.config_community = '8888'
        self.expect_community = '0:8888'
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __enableSubnetSharing(self):
        self.step.genStep("Enable Subnet sharing and BGP redistribution on all appliances")
        for sp, sess in enumerate(self.spsessions):
            sess.execute('system auto-subnet enable')
            if self.is_821x:
                # subnet shared out permit all
                ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[sp])
                self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
                if 'custom_rtmap_to_subsh' in ret_ss_out:
                    subsh_key = 'custom_rtmap_to_subsh'
                else:
                    subsh_key = 'default_rtmap_to_subsh'
                for key in ret_ss_out[subsh_key]['prio']:
                    ret_ss_out[subsh_key]['prio'][str(key)]['set']['action'] = 'permit'
                res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[sp])
                self.step.genInfo("res_ss_out: %s" % res_ss_out)
            else:
                sess.execute('system auto-subnet add-local-lan enable')
                sess.execute('system auto-subnet add-local-wan enable')
                sess.execute('system auto-subnet bgp-redistribute enable')

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, 15)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                response = response.split('----\r\n')[1]
                man_tunnel = []
                for i in response.split('\n'):
                    if not 'passThrough' in i:
                        man_tunnel.append(i)
                count = str(man_tunnel).count("Up - Active")

                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def __configBGP(self, id=0):
        self.step.genStep("Configure BGP on %s" % self.vrs_name[id])
        configVRBGPEnhanced(self.vrs[id]['vr_sess'], self.bgp_on_vr[str(id)])

        self.step.genStep("Config a static routes %s on %s" % (self.bgp_on_vr[str(id)]['subnet'], self.vrs_name[id]))
        configVRRoutes(self.vrs[id]['vr_sess'],self.bgp_on_vr[str(id)]['subnet'][0],self.bgp_on_vr[str(id)]['subnet'][1])

        if id == 0:
            self.step.genStep("Config BGP on %s to send-community: %s" % (self.vrs_name[0], self.config_community))
            self.vrs[0]['vr_sess'].execute("", timeout=120)
            self.vrs[0]['vr_sess'].execute("conf t")
            self.vrs[0]['vr_sess'].execute("no route-map HJR permit 10")
            self.vrs[0]['vr_sess'].execute("route-map HJR permit 10")
            self.vrs[0]['vr_sess'].execute("set community %s additive" % self.config_community)
            self.vrs[0]['vr_sess'].execute("exit")
            self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vr8_asn)
            self.vrs[0]['vr_sess'].execute("neighbor %s remote-as %s" % (self.s2_lan0, self.s2_bgp_asn))
            self.vrs[0]['vr_sess'].execute("neighbor %s send-community" % self.s2_lan0)
            self.vrs[0]['vr_sess'].execute("neighbor %s route-map HJR out" % self.s2_lan0)
            self.vrs[0]['vr_sess'].execute("end")
            self.vrs[0]['vr_sess'].execute("write", timeout=120)
            time.sleep(15)

        self.step.genStep("Configure BGP on %s" % self.sp_name[id])
        self.BGPCli.configBGP(id, self.spsessions[id], self.bgp_config[id], self.bgp_on_sp[id])

        for num, nbr in enumerate(self.bgp_on_sp[id]):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[id], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def test_BGP_Bug_Fixed_44874(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-44784 only affect 8.1.7+")
        else:
            self.__enableSubnetSharing()
            self.__configBGP(2)
            self.__configTunnels()

            self.__configBGP(0)
            time.sleep(30)
            self.__verifyBGPLearned(0, 1, self.vr8_g1)
            self.__verifyBGPLearned(2, 1, self.s2_wan0)
            self.__verifyCommunityAdvertised(2)

            self.__configBGP(1)
            time.sleep(30)
            self.__verifyBGPLearned(1, 0, self.vr7_g2)
            self.__verifyBGPLearned(2, 0, self.e2_wan0)
            self.__verifyBGPLearned(2, 1, self.s2_wan0)
            self.__verifyCommunityAdvertised(2)

    def __verifyBGPLearned(self, sp=0, with_community=0, bgp_learned_from_ip=''):
        self.step.genStep("Run 'sh subnet bgp' to verify BGP-Learned subnet on appliance %s" % self.sp_name[sp])
        if sp == 2:
            for num in range(1, 31):
                self.step.genInfo("Loop %s/31 to check appliance if learned the expected route yet" % num)
                ret = self.spsessions[sp].execute('show subnet bgp')
                if self.expected_subnet in ret:
                    self.step.genInfo("Found one")
                    break
                self.step.genInfo("Sleep 10 seconds and retry again")
                time.sleep(10)
        time.sleep(30)
        sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[sp], 'bgp')
        subnet_found = False
        for i, row in enumerate(sp_subnet):
            subnet = row.strip().split(' ') if self.beyond_817 else row.strip().split(':')
            sn = [_f for _f in subnet if _f]
            is_subnet = True if sn[0][:1].isdigit() else False
            if is_subnet:
                if str(sn[0]) == self.expected_subnet:
                    self.step.genInfo("Found BGP-Learned route: %s" % row.strip())
                    if str(bgp_learned_from_ip) in row.strip():
                        subnet_found = True
                        if with_community == 1:
                            self.step.genStep("%s should adv with community %s" % (sn[0],self.expect_community))
                            assert_true(self.expect_community in row.strip())
                        else:
                            self.step.genStep("%s should adv without community %s" % (sn[0], self.expect_community))
                            assert_true(self.expect_community not in row.strip())
                        break
        assert_true(subnet_found)

    def __verifyCommunityAdvertised(self, vr_index=2):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        output = getVRSpecifyRoute(self.vrs[vr_index]['vr_sess'], self.expected_subnet, bestpath=1)
        exp_metric_0 = 'metric %s' % self.vr_metric[0]
        exp_metric_1 = 'metric %s' % self.vr_metric[1]
        if exp_metric_0 in str(output):
            self.step.genStep("%s should be adv with community %s" % (self.expected_subnet, self.expect_community))
            assert_true(str(self.expect_community) in str(output))
        elif exp_metric_1 in str(output):
            self.step.genStep("%s should be adv without community %s" % (self.expected_subnet, self.expect_community))
            assert_true(str(self.expect_community) not in str(output))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            if self.beyond_817:
                configVRRoutes(self.vrs[0]['vr_sess'], self.bgp_on_vr['0']['subnet'], do_remove='remove')
                configVRRoutes(self.vrs[1]['vr_sess'], self.bgp_on_vr['1']['subnet'], do_remove='remove')
                configVRRoutes(self.vrs[2]['vr_sess'], self.bgp_on_vr['2']['subnet'], do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.beyond_817:
                self.step.genStep("Delete all exist tunnels")
                deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)