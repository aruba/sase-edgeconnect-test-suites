import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import appliancehelper
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestVerifyBGPIsNotBlockedWhenHardenStatefulInterfaces
]
class TestVerifyBGPIsNotBlockedWhenHardenStatefulInterfaces(TestCase):
    """
    vxoa-24530: verify_bgp_is_not_blocked_when_harden_or_stateful_interfaces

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
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.dc_wan0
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
        self.vr1_export = int('d', 16)
        self.vr1_pwd = genRandomChar("alphabet", 8)
        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'PE-router'
        self.vr2_export = int('d', 16)
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = int('7f', 16)
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch-transit'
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
            [self.vr1_asn, self.dc_wan0, self.bgp_asn, self.vr1_pwd, self.vr_bgp_redistribute],
            [self.vr2_asn, self.dc_wan1, self.bgp_asn, self.vr2_pwd, self.vr_bgp_redistribute],
            [self.vr3_asn, self.dc_lan0, self.bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr4_asn, self.dc_lan1, self.bgp_asn, self.vr4_pwd, self.vr_bgp_redistribute]
        ]
        # Harden or Stateful
        self.harden = random.randint(1,2)
        # Interfaces
        self.if_list = [
            ['wan0', "system router rtr3 ip %s" % self.dc_wan0],
            ['wan1', "system router rtr4 ip %s" % self.dc_wan1]
        ]
        # Interface to be tested
        self.if_num = random.randint(0,1)
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        # vxoa version
        self.sp_version = getApplianceVersion(self.spsessions[0], 'first_3d_int')

    def test_VerifyBGPIsNotBlockedWhenHardenStatefulInterfaces(self):
        self.step.genStep("On DC-ECV Set Harden or Stateful on interface %s" % self.if_list[self.if_num][0])
        self.spsessions[0].execute('%s security-mode %s' % (self.if_list[self.if_num][1], self.harden))

        # For appliance version < 8.1.6.X: need to config static /32 mgmt route for bgp peer.
        # For appliance version > 8.1.6.X: no need to add /32 mgmt route as by default we add /24 route to mgmt table
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        if not self.beyond_817:
            self.step.genStep("For version < 8.1.6.X: need to config static /32 mgmt route for bgp peer.")
            static_ip = self.vr1_g2 if self.if_num == 0 else self.vr2_g2
            static_route = "ip route %s /32 %s" % (static_ip, static_ip)
            self.spsessions[0].execute('no %s' % static_route)
            self.spsessions[0].execute("%s wan%s" % (static_route, self.if_num))
        else:
            self.step.genStep("For version > 8.1.6.X: no need to add /32 route as by default we add /24 route to mgmt")

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
            assert_true(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Reset harden stateful interface to be normal')
            self.spsessions[0].execute('%s security-mode 0' % self.if_list[self.if_num][1])

            self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
            if not self.beyond_817:
                self.step.genStep("For version < 8.1.6.X: need to remove static /32 mgmt route for bgp peer.")
                static_ip = self.vr1_g2 if self.if_num == 0 else self.vr2_g2
                static_route = "ip route %s /32 %s" % (static_ip, static_ip)
                self.spsessions[0].execute('no %s' % static_route)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)