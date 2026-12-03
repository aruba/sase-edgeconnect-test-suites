import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestILRMAllRedistributeRoutesFromPeerAndVerifyShowInSubnetTable
]
class TestILRMAllRedistributeRoutesFromPeerAndVerifyShowInSubnetTable(TestCase):
    """
    vxoa-24576: ILRM - ALL - Redistribute routes from each peer and verify show in subnet table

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
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]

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
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)

        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch-transit'
        self.vr4_export = 4294967295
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
        self.vr_routes_nexthop = [(lab_credentials.get('ip_0901')), (lab_credentials.get('ip_0908')), (lab_credentials.get('ip_0895')), (lab_credentials.get('ip_0904'))]
        # subnet bgp identify code
        self.bgp_key = {
            (lab_credentials.get('ip_2377')): 'BGP-PE learned from %s' % self.vr1_ip,
            (lab_credentials.get('ip_2432')): 'BGP-PE learned from %s' % self.vr2_ip,
            (lab_credentials.get('ip_2454')): 'BGP-Branch learned from %s' % self.vr3_ip,
            (lab_credentials.get('ip_2484')): 'BGP-Transit learned from %s' % self.vr4_ip
        }
        self.bgp2_key = {
            (lab_credentials.get('ip_2377')): 'LRN_BGP/PE,%s' % self.vr1_ip,
            (lab_credentials.get('ip_2432')): 'LRN_BGP/PE,%s' % self.vr2_ip,
            (lab_credentials.get('ip_2454')): 'LRN_BGP/BR,%s' % self.vr3_ip,
            (lab_credentials.get('ip_2484')): 'LRN_BGP/TR,%s' % self.vr4_ip
        }
        self.bgp3_key = {
            (lab_credentials.get('ip_2377')): 'LRN_BGP/EBGP,%s' % self.vr1_ip,
            (lab_credentials.get('ip_2432')): 'LRN_BGP/EBGP,%s' % self.vr2_ip,
            (lab_credentials.get('ip_2454')): 'LRN_BGP/EBGP,%s' % self.vr3_ip,
            (lab_credentials.get('ip_2484')): 'LRN_BGP/EBGP,%s' % self.vr4_ip
        }

    def test_ILRMAllRedistributeRoutesFromPeerAndVerifyShowInSubnetTable(self):
        for num, sn in enumerate(self.vr_static_routes):
            configVRRoutes(self.vrs[num]['vr_sess'], sn, do_remove='remove')

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])
            self.step.genStep("Configure a static ip route %s on %s" % (self.vr_static_routes[num],name))
            configVRRoutes(self.vrs[num]['vr_sess'], self.vr_static_routes[num], self.vr_routes_nexthop[num])

        self.step.genStep("Configure BGP Peers on four interfaces")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        for num, nbr in enumerate(self.bgp_nbr):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Sleep 45 seconds")
        time.sleep(45)

        self.step.genStep("Redistribute routes from each peer and verify show in subnet table")
        self.spsessions[0].execute('no cli session paging enable')
        subnets_bgp = self.BGPCli.getMaxSubnet(self.spsessions[0], 'bgp')
        matched_cnt = 0
        for row in subnets_bgp:
            # line starts with digit is route
            is_route = row.strip()[:1].isdigit()
            if is_route:
                sn = row.strip().split('/')
                if sn[0] in self.vr_static_routes:
                    matched_cnt += 1
                    self.step.genInfo("Matched subnet(%s): %s" % (sn[0], row.strip()))
                    is_bgp_1_key = self.bgp_key[str(sn[0])] in row.strip()
                    is_bgp_2_key = self.bgp2_key[str(sn[0])] in row.strip()
                    is_bgp_3_key = self.bgp3_key[str(sn[0])] in row.strip()
                    assert_true(is_bgp_1_key or is_bgp_2_key or is_bgp_3_key)
        self.step.genStep("Expected: %s, Matched: %s" % (len(self.vr_static_routes), matched_cnt))
        assert_equal(matched_cnt, len(self.vr_static_routes))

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