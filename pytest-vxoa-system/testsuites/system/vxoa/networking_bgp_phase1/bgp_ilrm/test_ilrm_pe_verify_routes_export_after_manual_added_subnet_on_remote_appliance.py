import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.TestILRMPEVerifyRoutesExportAfterManualAddedSubnetOnRemoteAppliance
]
class TestILRMPEVerifyRoutesExportAfterManualAddedSubnetOnRemoteAppliance(TestCase):
    """
    vxoa-4231:ILRM - PE-router - Verify routes export after manual added subnet on remote appliance.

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
        self.vrs_name = ['VR3-DC', 'VR2-DC', 'VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)

        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.sp_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.sp_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr8_g1 = self.tb_params['VR8-G1']

        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)

        # BGP config on DC-ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.sp_wan0
        self.bgp_redistribute = 'enable'
        # BGP config on Site2-ECV
        self.bgp_enable_s2 = 'enable'
        self.bgp_asn_s2 = 200
        self.bgp_router_ip_s2 = self.s2_wan0
        self.bgp_redistribute_s2 = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute],
            [self.bgp_enable_s2, self.bgp_asn_s2, self.bgp_router_ip_s2, self.bgp_redistribute_s2]
        ]

        # BGP Branch peer on DC-EVC lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch should select all by default, 4294967295 is for all checked.
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)

        # BGP PE-router peer on DC-EVC wan0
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

        # BGP Branch peer on Site2-EVC wan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch should select all by default, 4294967295 is for all checked.
        self.vr8_export = 4294967295
        self.vr8_pwd = genRandomChar("alphabet", 8)

        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_g1, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr2_g2, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.vr2_pwd]
        ]
        self.bgp_nbr_on_s2_ecv = [
            [self.vr8_g1, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr3_asn, self.sp_lan0, self.bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr2_asn, self.sp_wan1, self.bgp_asn, self.vr2_pwd, self.vr_bgp_redistribute],
            [self.vr8_asn, self.s2_lan0, self.bgp_asn_s2, self.vr8_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # create tunnel between dc-ecv and site2-ecv
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.sp_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.sp_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

        # Manual add subnet on remote appliance
        self.remote_subnet = [
            [(lab_credentials.get('ip_2719') + '/32'),50,'enable','enable','enable','disable','disable','Added by vxoa-4146']
        ]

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

    def test_ILRMPEVerifyRoutesExportAfterManualAddedSubnetOnRemoteAppliance(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP Branch on lan0 & Pe-Router(only Shared and Remote BGP) on wan0 on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        self.step.genStep("Configure BGP Branch on wan0 on Site2-ECV")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        self.__configTunnels()

        self.step.genStep("Verify appliance should export all routes to Branch peer")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr3 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr3_ip)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2677')))
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr3, vr3_subnet)
        assert_true(ret)

        self.step.genStep("Verify appliance should export 'Local and Local BGP' routes to PE-router peer")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr2 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr2_ip)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr2_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr2, vr2_subnet)
        assert_true(ret)

        self.step.genStep("Go to remote SP and manually add subnet")
        remote_subnet_configured = self.BGPCli.addSubnet(self.spsessions[1], self.remote_subnet)
        for i, sn in enumerate(self.remote_subnet):
            assert_true(sn[0] in remote_subnet_configured)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify once appliance learns new remote subnet")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        local_subnet_learned = self.BGPCli.getSubnet(self.spsessions[0], 'learned')
        added_subnet = []
        for i, sn in enumerate(self.remote_subnet):
            added_subnet.append(sn[0])
            assert_true(sn[0] in local_subnet_learned)

        clearAllVRInfo(self.vrs)
        self.vrs = createSpecificVRInfo(self.vrs_name)

        self.step.genStep("Verify appliance should then advertise to its Branch peer")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2719')))
        ret = self.BGPCli.verifySubnetExported(added_subnet, vr3_subnet)
        assert_true(ret)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        self.step.genStep("But NOT advertise to its PE-router peer")
        vr2_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetNotExported(added_subnet, vr2_subnet['bgp'])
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