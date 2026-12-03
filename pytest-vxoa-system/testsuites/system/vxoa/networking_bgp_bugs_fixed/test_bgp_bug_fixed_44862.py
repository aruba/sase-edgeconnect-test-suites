import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44862
]
class Test_BGP_Bug_Fixed_44862(TestCase):
    """
    VXOA-44915: bgp learned route not being removed from remote sp after disabled bgp-redistribute on local sp
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site2-ECV', 'Site2-ECV2']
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
        self.e2_wan0 = self.tb_params['site2-ecv2-wan0-ip']
        self.e2_lan0 = self.tb_params['site2-ecv2-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.dc_wan0
        self.bgp_redistribute = 'enable'
        # BGP config on Site2-ECV
        self.bgp_enable_s2 = 'enable'
        self.bgp_asn_s2 = 200
        self.bgp_router_ip_s2 = self.s2_wan0
        self.bgp_redistribute_s2 = 'enable'
        # BGP config on Site2-ECV2
        self.bgp_enable_e2 = 'enable'
        self.bgp_asn_e2 = 220
        self.bgp_router_ip_e2 = self.e2_wan0
        self.bgp_redistribute_e2 = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute],
            [self.bgp_enable_s2, self.bgp_asn_s2, self.bgp_router_ip_s2, self.bgp_redistribute_s2],
            [self.bgp_enable_e2, self.bgp_asn_e2, self.bgp_router_ip_e2, self.bgp_redistribute_e2]
        ]
        # BGP-Branch on DC-ECV Lan0 to VR3-G1
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch on Site2-ECV Lan0 to VR8-G1
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 228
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
        self.bgp_nbr_on_e2_ecv = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static', 'connected']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2454')), (lab_credentials.get('ip_2627'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_lan0, self.bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': [self.vr_static_routes[0], (lab_credentials.get('ip_0904'))]
            },
            '1': {
                'asn': self.vr8_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.s2_lan0, self.bgp_asn_s2, self.vr8_pwd, 60, 180, 0],
                    [self.e2_lan0, self.bgp_asn_e2, self.vr8_pwd, 60, 180, 0]
                ],
                'subnet': [self.vr_static_routes[1], (lab_credentials.get('ip_0924'))]
            }
        }
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['dc_e2', self.dc_wan0, self.e2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1],
            ['e2_dc', self.e2_wan0, self.dc_wan0, 2]
        ]
        self.tunnels_count = [2, 1, 1]
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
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
                count = response.count("Up - Active")
                count1 = response.count("passThrough")
                act_count = count - count1
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if act_count == exp_count:
                    break
                time.sleep(10)
            assert_equal(act_count, exp_count)

    def test_BGP_Bug_Fixed_44862(self):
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

        self.step.genStep("Configure BGP-Branch type peer on Site2-ECV lan0 to VR8-G1")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)

        self.step.genStep("Configure BGP-Branch type peer on Site2-ECV2 lan0 to VR8-G1")
        self.BGPCli.configBGP(2, self.spsessions[2], self.bgp_config[2], self.bgp_nbr_on_e2_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_e2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[2], nbr[0], self.expected_state)
            assert_true(ret)

        expected_subnet = "%s/32" % self.vr_static_routes[0]

        self.step.genStep("Verify %s should be redistributed to Site2-ECV" % self.vr_static_routes[0])
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[2][0])
        time.sleep(10)
        subnet_on_s2 = self.BGPCli.getSubnet(self.spsessions[1])
        assert_true(expected_subnet in subnet_on_s2)

        self.step.genStep("Wait 15 seconds")
        time.sleep(25)

        self.step.genStep("Verify %s should be redistributed to Site2-ECV2" % self.vr_static_routes[0])
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[2], self.tunnels[3][0])
        time.sleep(10)
        subnet_on_e2 = self.BGPCli.getSubnet(self.spsessions[2])
        assert_true(expected_subnet in subnet_on_e2)

        self.step.genStep("Verify %s should be redistributed to VR8" % self.vr_static_routes[0])
        vr8_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=10)
        assert_true(self.vr_static_routes[0] in vr8_subnet['bgp'] or expected_subnet in vr8_subnet['bgp'])

        self.step.genStep("DC-ECV disable 'Redistribute BGP routes to SP Peers'")
        if self.is_821x:
            # subnet shared out deny bgp
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'bgp':
                    ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'deny'
            res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss_out: %s" % res_ss_out)
        else:
            self.spsessions[0].execute("system auto-subnet bgp-redistribute disable")
        self.spsessions[0].execute("wr m")

        self.step.genStep("Wait more then 180 seconds for BGP state update.")
        time.sleep(180)

        self.step.genStep("Verify %s should be removed from Site2-ECV" % self.vr_static_routes[0])
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[2][0])
        time.sleep(10)
        subnet_on_s2 = self.BGPCli.getSubnet(self.spsessions[1])
        assert_true(expected_subnet not in subnet_on_s2)

        self.step.genStep("Wait 15 seconds")
        time.sleep(15)

        self.step.genStep("Verify %s should be removed from Site2-ECV2" % self.vr_static_routes[0])
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[2], self.tunnels[3][0])
        time.sleep(10)
        subnet_on_e2 = self.BGPCli.getSubnet(self.spsessions[2])
        assert_true(expected_subnet not in subnet_on_e2)

        time.sleep(10)

        self.step.genStep("Verify %s should be removed from VR8" % self.vr_static_routes[0])
        vr8_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        assert_true(self.vr_static_routes[0] not in vr8_subnet['bgp'] and expected_subnet not in vr8_subnet['bgp'])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.is_821x:
                # subnet shared out deny bgp
                ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
                self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
                for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                    if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'bgp':
                        ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'permit'
                res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
                self.step.genInfo("res_ss_out: %s" % res_ss_out)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)