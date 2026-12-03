import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44351
]
class Test_BGP_Bug_Fixed_44351(TestCase):
    """
    VXOA-45068: SP BGP advertises the wrong community
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR3-DC', 'VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.dc_wan0
        self.bgp_redistribute = 'enable'
        self.s2_bgp_enable = 'enable'
        self.s2_bgp_asn = 200
        self.s2_bgp_router_ip = self.s2_wan0
        self.s2_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute],
            [self.s2_bgp_enable, self.s2_bgp_asn, self.s2_bgp_router_ip, self.s2_bgp_redistribute]
        ]
        # Branch on VR3
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch on VR8
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        self.vr8_export = 4294967295
        self.vr8_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd]
        ]
        self.bgp_nbr_on_s2_ecv = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2454')),(lab_credentials.get('ip_2627'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_lan0, self.bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': [self.vr_static_routes[0], (lab_credentials.get('ip_0908'))]
            },
            '1': {
                'asn': self.vr8_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.s2_lan0, self.s2_bgp_asn, self.vr8_pwd, 60, 180, 0]
                ],
                'subnet': [self.vr_static_routes[1], (lab_credentials.get('ip_0919'))]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # community
        self.comm_list = [
            # less then 8
            ['103', '0:103'],
            # more then 8, We should show up to 8 communities
            ['1:10 2:20 3:30 4:40 5:50 6:60 7:70 8:80 9:90 10:100', '1:10,2:20,3:30,4:40,5:50,6:60,7:70,8:80']
        ]
        self.expected_subnet = '%s/32' % self.vr_static_routes[0]
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond_8194 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0359')))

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
                passthrough_count = response.count("passThrough")
                total_count = response.count("Up - Active")
                count = total_count - passthrough_count
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def test_BGP_Bug_Fixed_44351(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-44351 only affect 8.1.7+")
        else:
            self.__configTunnels()

            for key in self.bgp_on_vr:
                vr_name = self.vrs_name[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_bgp = self.bgp_on_vr[str(key)]
                vr_subnet = self.bgp_on_vr[str(key)]['subnet'][0]
                vr_nexthop = self.bgp_on_vr[str(key)]['subnet'][1]
                self.step.genStep("Configure BGP on VR: %s" % vr_name)
                configVRBGPEnhanced(vr_sess, vr_bgp)
                self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
                configVRRoutes(vr_sess, vr_subnet, vr_nexthop)

            self.step.genStep("Configure BGP-Branch type peer on DC-ECV lan0 to VR3-G1")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)
            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            self.step.genStep("Configure BGP-Branch type peer on Site2-ECV lan0 to VR8-G1")
            self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)
            for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state[0])
                assert_true(ret)

            for com_num in [0, 1]:
                self.step.genStep("Config BGP to send-community: %s" % self.comm_list[com_num][0])
                self.vrs[0]['vr_sess'].execute("", timeout=120)
                self.vrs[0]['vr_sess'].execute("conf t")
                self.vrs[0]['vr_sess'].execute("no route-map HJR permit 10")
                self.vrs[0]['vr_sess'].execute("route-map HJR permit 10")
                self.vrs[0]['vr_sess'].execute("set community %s additive" % self.comm_list[com_num][0])
                self.vrs[0]['vr_sess'].execute("exit")
                self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vr3_asn)
                self.vrs[0]['vr_sess'].execute("neighbor %s remote-as %s" % (self.dc_lan0, self.bgp_asn))
                self.vrs[0]['vr_sess'].execute("neighbor %s send-community" % self.dc_lan0)
                self.vrs[0]['vr_sess'].execute("neighbor %s route-map HJR out" % self.dc_lan0)
                self.vrs[0]['vr_sess'].execute("end")
                self.vrs[0]['vr_sess'].execute("write", timeout=120)
                time.sleep(15)

                self.step.genStep("Sleep 60 seconds")
                time.sleep(60)

                self.__verifyCommunity(0, com_num)

                self.step.genStep("Sleep 15 seconds")
                time.sleep(15)

                self.__verifyCommunity(1, com_num, 1)

    def __verifyCommunity(self, sp=0, com_num=0, is_remote_sp=0):
        exm_comm = self.comm_list[com_num][1]
        if self.beyond_8194 and com_num == 1:
            exm_comm = self.comm_list[com_num][0].replace(' ', ',')
        self.step.genStep("Run 'sh subnet' to verify community info on appliance %s" % self.sp_name[sp])
        self.step.genStep("We should see expected community %s for BGP-Learned routes" % exm_comm)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[sp], self.tunnels[sp][0])
        sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[sp], 'bgp')
        act_community = ''
        for i, row in enumerate(sp_subnet):
            subnet = row.strip().split(' ')
            sn = [_f for _f in subnet if _f]
            is_subnet = True if sn[0][:1].isdigit() else False
            if is_subnet:
                if str(sn[0]) == self.expected_subnet:
                    self.step.genInfo("Found BGP-Learned route: %s" % sn)
                    act_community = sn[4] if is_remote_sp == 1 else sn[5]
                    break
        self.step.genInfo("act community: %s" % act_community)
        self.step.genInfo("exp community: %s" % exm_comm)
        assert_equal(act_community, exm_comm)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
