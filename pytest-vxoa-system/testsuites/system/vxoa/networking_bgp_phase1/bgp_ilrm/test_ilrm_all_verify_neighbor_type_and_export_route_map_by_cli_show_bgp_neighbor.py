import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestILRMAllVerifyNeighborTypeAndExportRouteMapByCliShowBgpNeighbor
]
class TestILRMAllVerifyNeighborTypeAndExportRouteMapByCliShowBgpNeighbor(TestCase):
    """
    vxoa-24579: ILRM - ALL - Verify neighbor type and export route map by cli show bgp neighbor

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV']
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
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        ]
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
        self.bgp_nbr_on_dc_ecv = [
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
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.step.genInfo("is_821x: %s" % self.is_821x)

    def test_ILRMAllVerifyNeighborTypeAndExportRouteMapByCliShowBgpNeighbor(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP Branch on lan0 & Branch-transit on wan0 on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        wait_time = 60 if self.is_821x else 30
        self.step.genStep("Sleep %s seconds" % wait_time)
        time.sleep(wait_time)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        if self.is_821x:
            self.step.genStep("Verify neighbor inbound/outbound route map by cli show bgp neighbor")
            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                ret_in = self.BGPCli.getBGPPeerRouteMap(self.spsessions[0], nbr[0], 'inbound')
                ret_out = self.BGPCli.getBGPPeerRouteMap(self.spsessions[0], nbr[0], 'outbound')
                assert_equal(ret_in, "bgp_%s_in" % str(nbr[0]).replace('.', ''))
                assert_equal(ret_out, "bgp_%s_out" % str(nbr[0]).replace('.', ''))
        else:
            self.step.genStep("Verify neighbor type and export route map by cli show bgp neighbor")
            ret = self.BGPCli.verifyBGPPeerNbrTypeAndExportMap(self.spsessions[0], self.bgp_nbr_on_dc_ecv)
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