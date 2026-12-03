import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_39620
]
class Test_BGP_Bug_Fixed_39620(TestCase):
    """
    VXOA-45001: BGP learned route not removed when local route for same prefix added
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
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')

    def test_BGP_Bug_Fixed_39620(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-39620 only affect 8.1.7+")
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

            self.step.genStep("Configure BGP-Branch type peer on DC-ECV wan0 to VR1-G2")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            self.step.genStep(("configured bgp peer to advertise 0.0.0.0/0 route"))
            configVRRoutes(self.vrs[0]['vr_sess'], ('0.0.0.0'))

            self.step.genStep("Config 'default-information originate' for BGP to distribute a default route")
            self.vrs[0]['vr_sess'].execute("", timeout=120)
            self.vrs[0]['vr_sess'].execute("conf t")
            self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vr1_asn)
            self.vrs[0]['vr_sess'].execute("default-information originate")
            self.vrs[0]['vr_sess'].execute("end")
            self.vrs[0]['vr_sess'].execute("write", timeout=120)
            time.sleep(15)

            self.step.genStep("Sleep 30 seconds for BGP session flap")
            time.sleep(30)

            self.step.genStep("Once this route appears in appliance's Route page.")
            vr1_import_1 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr1_g2)
            assert_true(('0.0.0.0/0') in vr1_import_1)

            self.step.genStep(("Add same route 0.0.0.0/0 with NH in the appliance with lower metric."))
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s advertize enable') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s advertize-bgp enable') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s advertize-ospf enable') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s comment ""') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s dir from-lan') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s exclude disable') % self.vr1_g2)
            self.spsessions[0].execute(('subnet 0.0.0.0/0 nexthop %s metric 10') % self.vr1_g2)

            self.step.genStep(("Expect result should be: keep the manual added 0.0.0.0, withdraw the bgp-learned 0.0.0.0"))
            self.step.genStep('Expect result was changed after VXOA-45000: allow default routes to be learned from peers')
            self.step.genStep(("We should see two 0.0.0.0, one manual added with metric 10, one bgp-learned with metric 70"))
            subnet_ret = []
            sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[0])
            for i, row in enumerate(sp_subnet):
                subnet = row.strip().split(' ')
                sn = [_f for _f in subnet if _f]
                is_subnet = True if sn[0][:1].isdigit() else False
                # Skip 0.0.0.0/0 AUTO subnet
                is_full_zero_network = False if (sn[0] == ('0.0.0.0/0') and 'AUTO' in sn) else True
                if is_subnet and is_full_zero_network:
                    if sn[0] == ('0.0.0.0/0'):
                        subnet_ret.append(sn[0])
                        self.step.genInfo("Found matched route: %s" % sn)
            assert_equal(len(subnet_ret), 2)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            if self.beyond_817:
                self.step.genStep(('Remove the configured route 0.0.0.0'))
                self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.vr1_g2)
                configVRRoutes(self.vrs[0]['vr_sess'], ('0.0.0.0'), do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)