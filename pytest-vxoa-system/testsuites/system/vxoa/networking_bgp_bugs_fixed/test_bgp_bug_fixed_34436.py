import lab_credentials
import pytest
import re

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_34436
]
class Test_BGP_Bug_Fixed_34436(TestCase):
    """
    VXOA-45179: Irrespective of BGP state BGP Up time keep ticking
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
        self.vrs_name = ['VR1-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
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
        # Branch on wan0
        self.vr1_ip = self.vr1_g2
        self.vr1_asn = 101
        self.vr1_import = 'enable'
        self.vr1_metric = 0
        self.vr1_type = 'Branch'
        self.vr1_export = 4294967295
        self.vr1_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2377'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr1_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_wan0, self.bgp_asn, self.vr1_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[0]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Admin Down']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')

    def test_BGP_Bug_Fixed_34436(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-34436 only affect 8.1.7+")
        else:
            for key in self.bgp_on_vr:
                vr_name = self.vrs_name[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_bgp = self.bgp_on_vr[str(key)]
                vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                self.step.genStep("Configure BGP on VR: %s" % vr_name)
                configVRBGPEnhanced(vr_sess, vr_bgp)
                self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
                configVRRoutes(vr_sess, vr_subnet)

            self.step.genStep("Configure BGP-Branch type peer on DC-ECV wan0 to VR1-G2")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (self.vr1_g2, self.expected_state[0]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr1_g2, self.expected_state[0])
            assert_true(ret)

            self.step.genStep("Sleep 15 seconds")
            time.sleep(15)

            self.__verifyBGPUpTime(0)

            self.step.genStep("Admin Down bgp neighbor %s" % self.vr1_g2)
            self.spsessions[0].execute('bgp neighbor %s disable' % self.vr1_g2)
            self.step.genStep("Sleep 15 seconds")
            time.sleep(15)

            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (self.vr1_g2, self.expected_state[1]))
            ret2 = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr1_g2, self.expected_state[1])
            assert_true(ret2)

            self.step.genStep("Sleep 15 seconds")
            time.sleep(15)

            self.__verifyBGPUpTime(1)

    def __verifyBGPUpTime(self, zero_up_time=1):
        self.step.genStep("bgp nbr up time should be reset to 0 when not in established state")
        output = self.spsessions[0].execute('show bgp neighbor')
        up_time = re.findall(r'Up Time:(.*),\s+', output, re.M)[0].split(',')[0].strip()
        self.step.genInfo("Up Time: %s" % up_time)
        #up_time= up_time.split(' ')[1]
        if zero_up_time == 1:
            assert_true(up_time == '0s')
        else:
            assert_true(up_time != '0s')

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