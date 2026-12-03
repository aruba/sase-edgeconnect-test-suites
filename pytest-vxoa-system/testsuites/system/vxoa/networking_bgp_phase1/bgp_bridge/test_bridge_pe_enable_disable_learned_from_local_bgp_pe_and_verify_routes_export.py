import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_bridge_common,
    pytest.mark.TestBridgePEEnableDisablePEAndVerifyRoutesExport
]
class TestBridgePEEnableDisablePEAndVerifyRoutesExport(TestCase):
    """
    vxoa-4381:Bridge - PE-router - Enable Disable Learned from local BGP PE-router and Verify route export.

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['Site4-ECV', 'Site3-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR11-Site4', 'VR12-Site4', 'VR9-Site3', 'VR10-Site3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.s4_bvi0 = self.tb_params['site4-ecv-bvi0-ip']
        self.s4_bvi1 = self.tb_params['site4-ecv-bvi1-ip']
        self.s3_wan0 = self.tb_params['site3-ecv-wan0-ip']
        self.s3_lan0 = self.tb_params['site3-ecv-lan0-ip']
        self.vr11_g2 = self.tb_params['VR11-G2']
        self.vr12_g2 = self.tb_params['VR12-G2']
        self.vr9_g2 = self.tb_params['VR9-G2']
        self.vr10_g2 = self.tb_params['VR10-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on Site4-ECV
        self.s4_bgp_enable = 'enable'
        self.s4_bgp_asn = 400
        self.s4_bgp_router_ip = self.s4_bvi0
        self.s4_bgp_redistribute = 'enable'
        # BGP config on Site3-ECV
        self.s3_bgp_enable = 'enable'
        self.s3_bgp_asn = 300
        self.s3_bgp_router_ip = self.s3_wan0
        self.s3_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.s4_bgp_enable, self.s4_bgp_asn, self.s4_bgp_router_ip, self.s4_bgp_redistribute],
            [self.s3_bgp_enable, self.s3_bgp_asn, self.s3_bgp_router_ip, self.s3_bgp_redistribute]
        ]
        # Branch on VR11
        self.vr11_ip = self.vr11_g2
        self.vr11_asn = 401
        self.vr11_import = 'enable'
        self.vr11_metric = 0
        self.vr11_type = 'PE-router'
        # nbr export map refer to bug 32700
        # Route Export Policies for PE-router only select(by default):
        #     "Locally configured"
        #     "Learned from a local BGP branch peer"
        #     "Learned from a local BGP branch-transit peer"
        #     "Learned from a local BGP PE router"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map 1d' is hex value 1d, need to convert to int
        self.vr11_export = int('1d', 16)
        self.vr11_pwd = genRandomChar("alphabet", 8)
        # PE-router on VR12
        self.vr12_ip = self.vr12_g2
        self.vr12_asn = 402
        self.vr12_import = 'enable'
        self.vr12_metric = 0
        self.vr12_type = 'PE-router'
        # nbr export map refer to bug 32700
        # Route Export Policies for PE-router only select(by default):
        #     "Locally configured"
        #     "Learned from a local BGP branch peer"
        #     "Learned from a local BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map d' is hex value d, need to convert to int
        self.vr12_export = int('d', 16)
        self.vr12_pwd = genRandomChar("alphabet", 8)
        # Branch on VR9
        self.vr9_ip = self.vr9_g2
        self.vr9_asn = 301
        self.vr9_import = 'enable'
        self.vr9_metric = 0
        self.vr9_type = 'Branch'
        # nbr export map refer to bug 32700, default value is 4294967295
        self.vr9_export = 4294967295
        self.vr9_pwd = genRandomChar("alphabet", 8)
        # PE-router on VR10
        self.vr10_ip = self.vr10_g2
        self.vr10_asn = 302
        self.vr10_import = 'enable'
        self.vr10_metric = 0
        self.vr10_type = 'Branch-transit'
        # nbr export map refer to bug 32700, default value is 4294967295
        self.vr10_export = 4294967295
        self.vr10_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_s4 = [
            [self.vr11_ip, self.vr11_asn, self.vr11_import, self.vr11_metric, self.vr11_type, self.vr11_export,
             self.vr11_pwd],
            [self.vr12_ip, self.vr12_asn, self.vr12_import, self.vr12_metric, self.vr12_type, self.vr12_export,
             self.vr12_pwd]
        ]
        self.bgp_nbr_on_s3 = [
            [self.vr9_ip, self.vr9_asn, self.vr9_import, self.vr9_metric, self.vr9_type, self.vr9_export, self.vr9_pwd],
            [self.vr10_ip, self.vr10_asn, self.vr10_import, self.vr10_metric, self.vr10_type, self.vr10_export,
             self.vr10_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr11_asn, self.s4_bvi0, self.s4_bgp_asn, self.vr11_pwd, self.vr_bgp_redistribute],
            [self.vr12_asn, self.s4_bvi1, self.s4_bgp_asn, self.vr12_pwd, self.vr_bgp_redistribute],
            [self.vr9_asn, self.s3_wan0, self.s3_bgp_asn, self.vr9_pwd, self.vr_bgp_redistribute],
            [self.vr10_asn, self.s3_lan0, self.s3_bgp_asn, self.vr10_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # create tunnel between site4-ecv and site3-ecv
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['s4_s3', self.s4_bvi0, self.s3_wan0, 0],
            ['s3_s4', self.s3_wan0, self.s4_bvi0, 1]
        ]
        self.tunnels_count = [1, 1]
        # PE-router default export and then enable disable "Learned from a local BGP PE router"
        self.vr11_export_disable = int('d', 16)
        # subnet not export
        self.subnet_not_export = ['PE']
        # check if vxoa 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num,sess in enumerate(self.spsessions):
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

    def test_BridgePEEnableDisablePEAndVerifyRoutesExport(self):
        self.__configTunnels()

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Config BGP Peers Branch on bvi0 & Pe-Router on bvi1 on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_s4)

        self.step.genStep("Config BGP Peers Branch on wan0 & Branch-transit on lan0 on %s" % self.sp_name[1])
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s3)

        for num, nbr in enumerate(self.bgp_nbr_on_s4):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s3):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Get appliance export subnet for PE-router peer")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr11 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr11_ip)
        self.step.genStep("Get VR11 subnet")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr11_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2389')))
        self.step.genStep("Verify routes export to PE-router peer")
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr11, vr11_subnet)
        assert_true(ret)

        self.step.genStep("Edit PE-router peer and disable 'Learned from a local BGP PE router'")
        self.spsessions[0].execute("bgp neighbor %s export-map %d" % (self.vr11_ip, self.vr11_export_disable))
        if self.is_821x:
            self.bgp_nbr_on_s4[0][5] = self.vr11_export_disable
            self.BGPCli.convertAndSetPeerRouteMap(0, self.spsessions[0], self.bgp_nbr_on_s4[0], 0)
        self.spsessions[0].execute("write memory")
        time.sleep(45)

        self.step.genStep("Verify appliance doesn't redistribute local PE router routes to this peer")
        if self.is_821x:
            self.step.genStep("Get appliance export subnet for PE-router peer")
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            subnet_export_to_vr11 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr11_ip)
            self.step.genStep("Get VR11 subnet")
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            vr11_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2389')))
            self.step.genStep("Verify routes export to PE-router peer")
            ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr11, vr11_subnet)
            assert_true(ret)
        else:
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            subnet_local_pe = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr11_ip, self.subnet_not_export)
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            vr11_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2682')))
            ret = self.BGPCli.verifySubnetNotExported(subnet_local_pe, vr11_subnet['bgp'])
            assert_true(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)