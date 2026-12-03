import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestILRMAllVerifyApplianceNotAdvertiseBGPLearnedWithRedistributeUnchecked
]
class TestILRMAllVerifyApplianceNotAdvertiseBGPLearnedWithRedistributeUnchecked(TestCase):
    """
    vxoa-24582: ILRM - ALL - Verify appliance not advertise bgp learned with Redistribute unchecked.

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV','Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR1-DC','VR2-DC','VR3-DC','VR4-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.sp_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.sp_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.sp_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.sp_wan0
        self.bgp_redistribute = 'disable'
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]

        # PE-router on wan0
        self.vr1_ip = self.vr1_g2
        self.vr1_asn = 101
        self.vr1_import = 'enable'
        self.vr1_metric = 0
        self.vr1_type = 'PE-router'
        # nbr export map refer to bug 32700
        # Route Export Policies for PE-router only select(by default):
        #     "Locally configured"
        #     "Learned from a local BGP branch peer"
        #     "Learned from a local BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map d' is hex value d, need to convert to int
        self.vr1_export = int('d', 16)
        self.vr1_pwd = genRandomChar("alphabet", 8)

        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'PE-router'
        # nbr export map refer to bug 32700
        # Route Export Policies for PE-router only select(by default):
        #     "Locally configured"
        #     "Learned from a local BGP branch peer"
        #     "Learned from a local BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map d' is hex value d, need to convert to int
        self.vr2_export = int('d', 16)
        self.vr2_pwd = genRandomChar("alphabet", 8)

        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch should select all by default, 4294967295 is for all checked.
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)

        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch-transit'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch-transit should select all expect(by default):
        #     "Remote BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map 3f' is hex value 3f, need to convert to int
        self.vr4_export = int('3f', 16)
        self.vr4_pwd = genRandomChar("alphabet", 8)

        # BGP Peers
        self.bgp_nbr = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd],
            [self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.vr2_pwd],
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr4_ip, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.vr4_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr1_asn, self.sp_wan0, self.bgp_asn, self.vr1_pwd, self.vr_bgp_redistribute],
            [self.vr2_asn, self.sp_wan1, self.bgp_asn, self.vr2_pwd, self.vr_bgp_redistribute],
            [self.vr3_asn, self.sp_lan0, self.bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr4_asn, self.sp_lan1, self.bgp_asn, self.vr4_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2377')),(lab_credentials.get('ip_2432')),(lab_credentials.get('ip_2454')),(lab_credentials.get('ip_2484'))]
        # create tunnel between dc-ecv and site2-ecv
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.sp_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.sp_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # check if vxoa 8.2.1.x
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

    def test_ILRMAllVerifyApplianceNotAdvertiseBGPLearnedWithRedistributeUnchecked(self):
        if self.is_821x:
            self.step.genStep("Config 'Redistribute routes to SD-WAN Fabric'")
            int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
            self.spsessions[0].execute('internal set modify - %s' % int_cli)
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 comment ""')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 enable')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 comment ""')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 enable')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 set setstr action:deny')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 comment ""')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 enable')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
            self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 set setstr action:permit')
            self.spsessions[0].execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')

        self.__configTunnels()

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])
            self.step.genStep("Configure a static ip route %s on %s" % (self.vr_static_routes[num], name))
            configVRRoutes(self.vrs[num]['vr_sess'], self.vr_static_routes[num])

        self.step.genStep("Configure BGP Peers on four interfaces")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        for num, nbr in enumerate(self.bgp_nbr):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Verify appliance not advertise bgp learned with Redistribute unchecked")
        # self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        # subnet_bgp = self.BGPCli.getSubnet(self.spsessions[0], 'bgp')
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_on_s2 = self.BGPCli.getSubnet(self.spsessions[1])
        for vsr in self.vr_static_routes:
            subnet = '%s/32' % vsr
            assert_true(subnet not in subnet_on_s2)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.is_821x:
                self.step.genStep("Config 'Redistribute routes to SD-WAN Fabric'")
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                self.spsessions[0].execute('internal set modify - %s' % int_cli)
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 enable')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 enable')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 20 set setstr action:permit')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 enable')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                self.spsessions[0].execute('rtmap custom_rtmap_to_subsh 30 set setstr action:permit')
                self.spsessions[0].execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)