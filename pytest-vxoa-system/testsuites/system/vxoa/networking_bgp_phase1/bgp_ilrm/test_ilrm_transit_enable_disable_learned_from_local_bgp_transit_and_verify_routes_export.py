import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.TestILRMTransitEnableDisableLocalBGPTransitAndVerifyRoutesExport
]
class TestILRMTransitEnableDisableLocalBGPTransitAndVerifyRoutesExport(TestCase):
    """
    vxoa-4256:ILRM - Branch-transit - Enable Disable Learned from local BGP branch-transit and verify export.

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
        self.vrs_name = ['VR3-DC','VR4-DC','VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on DC-ECV
        self.dc_bgp_enable = 'enable'
        self.dc_bgp_asn = 100
        self.dc_bgp_router_ip = self.dc_wan0
        self.dc_bgp_redistribute = 'enable'
        # BGP config on Site2-ECV
        self.s2_bgp_enable = 'enable'
        self.s2_bgp_asn = 200
        self.s2_bgp_router_ip = self.s2_wan0
        self.s2_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.dc_bgp_enable, self.dc_bgp_asn, self.dc_bgp_router_ip, self.dc_bgp_redistribute],
            [self.s2_bgp_enable, self.s2_bgp_asn, self.s2_bgp_router_ip, self.s2_bgp_redistribute]
        ]
        # BGP Branch peer on DC-EVC lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch-transit'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch-transit should select all expect(by default):
        #     "Remote BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map 3f' is hex value 3f, need to convert to int
        self.vr3_export = int('3f', 16)
        self.vr3_pwd = genRandomChar("alphabet", 8)

        # BGP PE-router peer on DC-EVC wan0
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

        # BGP Branch peer on Site2-EVC wan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch-transit'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch-transit should select all expect 'Remote Transit' by default.
        self.vr8_export = int('3f', 16)
        self.vr8_pwd = genRandomChar("alphabet", 8)

        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_g1, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr4_g1, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.vr4_pwd]
        ]
        self.bgp_nbr_on_s2_ecv = [
            [self.vr8_g1, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr3_asn, self.dc_lan0, self.dc_bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr4_asn, self.dc_lan1, self.dc_bgp_asn, self.vr4_pwd, self.vr_bgp_redistribute],
            [self.vr8_asn, self.s2_lan0, self.s2_bgp_asn, self.vr8_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # create tunnel between dc-ecv and site2-ecv
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

        # Branch-transit default and then disable "Learned from a local BGP branch-transit peer"
        self.vr4_export_disable = int('37', 16)
        # subnet not export
        self.subnet_not_export = ['BGP-Br-Transit']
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

    def test_ILRMTransitEnableDisableLocalBGPTransitAndVerifyRoutesExport(self):
        self.__configTunnels()

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP Branch on lan0 & Branch-transit on wan0 on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        self.step.genStep("Configure BGP Branch-transit on wan0 on Site2-ECV")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Verify appliance learns routes from Branch-transit peer")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        vr_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.dc_lan1)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Verify redistribute all routes to this peer except remote branch-transit peer routes")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr4 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr4_ip)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], exp_route=(lab_credentials.get('ip_2677')))
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr4, vr4_subnet)
        assert_true(ret)

        self.step.genStep("Edit Branch-Transit peer and disable 'Learned from a local BGP branch-transit peer'")
        if self.is_821x:
            self.bgp_nbr_on_dc_ecv[1][5] = self.vr4_export_disable
            self.BGPCli.convertAndSetPeerRouteMap(0, self.spsessions[0], self.bgp_nbr_on_dc_ecv[1], 0)
        else:
            self.spsessions[0].execute("bgp neighbor %s export-map %d" % (self.vr4_ip, self.vr4_export_disable))
        self.spsessions[0].execute("write memory")
        time.sleep(45)

        self.step.genStep("Verify appliance doesn't redistribute BGP-Br-Transit routes to this peer")
        if self.is_821x:
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            subnet_export_to_vr4 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr4_ip)
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], exp_route=(lab_credentials.get('ip_2677')))
            ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr4, vr4_subnet)
            assert_true(ret)
        else:
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            subnet_bgp_br_transit = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr3_ip, self.subnet_not_export)
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], exp_route=(lab_credentials.get('ip_2677')))
            ret = self.BGPCli.verifySubnetNotExported(subnet_bgp_br_transit, vr4_subnet['bgp'])
            assert_true(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)