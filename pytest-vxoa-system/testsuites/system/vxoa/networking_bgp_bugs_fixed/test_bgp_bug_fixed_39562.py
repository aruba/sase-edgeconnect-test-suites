import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_39562
]
class Test_BGP_Bug_Fixed_39562(TestCase):
    """
    VXOA-45152: 'advertise to SP peers' shows NO for bgp branch learned routes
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
        self.vrs_name = ['VR1-DC', 'VR2-DC', 'VR3-DC', 'VR4-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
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
        # Branch on wan0
        self.vr1_ip = self.vr1_g2
        self.vr1_asn = 101
        self.vr1_import = 'enable'
        self.vr1_metric = 0
        self.vr1_type = 'Branch'
        self.vr1_export = 4294967295
        self.vr1_pwd = genRandomChar("alphabet", 8)
        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'Branch-transit'
        self.vr2_export = 4294967295
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'PE-router'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 100
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch'
        self.vr4_export = 4294967295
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
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2377')), (lab_credentials.get('ip_2432')), (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_2484'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr1_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_wan0, self.bgp_asn, self.vr1_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[0]
            },
            '1': {
                'asn': self.vr2_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_wan1, self.bgp_asn, self.vr2_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[1]
            },
            '2': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_lan0, self.bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[2]
            },
            '3': {
                'asn': self.vr4_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_lan1, self.bgp_asn, self.vr4_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[3]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def test_BGP_Bug_Fixed_39562(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-39562 only affect 8.1.7+")
        else:
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            for key in self.bgp_on_vr:
                vr_name = self.vrs_name[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_bgp = self.bgp_on_vr[str(key)]
                vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                self.step.genStep("Configure BGP on VR: %s" % vr_name)
                configVRBGPEnhanced(vr_sess, vr_bgp)
                self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
                configVRRoutes(vr_sess, vr_subnet)

            self.step.genStep("Configure BGP Peers on four interfaces")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            self.step.genStep("Expect BGP-Learned routes from BGP peers should show with proper advertise flag.")
            sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[0], 'bgp')
            for i, row in enumerate(sp_subnet):
                subnet = row.strip().split(' ') if self.beyond_817 else row.strip().split(':')
                sn = [_f for _f in subnet if _f]
                is_subnet = True if sn[0][:1].isdigit() else False
                if is_subnet:
                    if self.is_821x:
                        sn_prefix = sn[0].split('/')[0]
                        if sn_prefix in self.vr_static_routes:
                            self.step.genInfo("Found matched route: %s" % sn)
                            # assert_equal(sn[-1].count('ADV,'), 1)
                            # assert_equal(sn[-1].count('ADV_'), 2)
                            self.step.genInfo("Advertise feature have been moved into route map rules")
                    else:
                        if sn[0].split('/')[0] == self.vr_static_routes[0]:
                            self.step.genInfo("Found matched route: %s" % sn)
                            # ADV,ADV_OSPF,ADV_BGP
                            assert_equal(sn[-1].count('ADV,'), 1)
                            assert_equal(sn[-1].count('ADV_'), 2)
                        elif sn[0].split('/')[0] == self.vr_static_routes[1]:
                            self.step.genInfo("Found matched route: %s" % sn)
                            # ADV,ADV_OSPF,ADV_BGP
                            assert_equal(sn[-1].count('ADV,'), 1)
                            assert_equal(sn[-1].count('ADV_'), 2)
                        elif sn[0].split('/')[0] == self.vr_static_routes[2]:
                            self.step.genInfo("Found matched route: %s" % sn)
                            # ADV,ADV_OSPF,ADV_BGP
                            # PE-router should NOT have the ADV,
                            assert_equal(sn[-1].count('ADV,'), 0)
                            assert_equal(sn[-1].count('ADV_'), 2)
                        elif sn[0].split('/')[0] == self.vr_static_routes[3]:
                            self.step.genInfo("Found matched route: %s" % sn)
                            # ADV,ADV_OSPF,ADV_BGP
                            assert_equal(sn[-1].count('ADV,'), 1)
                            assert_equal(sn[-1].count('ADV_'), 2)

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