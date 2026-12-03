import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_bridge_common,
    pytest.mark.TestBridgeTransitEnableDisableImportAndVerifyRouteImport
]
class TestBridgeTransitEnableDisableImportAndVerifyRouteImport(TestCase):
    """
    vxoa-4412:Bridge - Branch-transit - Enable Disable Enable Import and Verify routes import.

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['Site4-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR11-Site4']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_bvi0 = self.tb_params['site4-ecv-bvi0-ip']
        self.vr_ip = self.tb_params['VR11-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 400
        self.bgp_router_ip = self.sp_bvi0
        self.bgp_redistribute = 'enable'
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # BGP Peers
        self.nbr_ip = self.vr_ip
        self.nbr_asn = 401
        self.nbr_import = 'enable'
        self.nbr_metric = 0
        self.nbr_type = 'Branch-transit'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch-transit should select all expect(by default):
        #     "Remote BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map 3f' is hex value 3f, need to convert to int
        self.nbr_export = int('3f', 16)
        self.nbr_pwd = genRandomChar("alphabet", 8)
        self.bgp_nbr = [
            [self.nbr_ip, self.nbr_asn, self.nbr_import, self.nbr_metric, self.nbr_type, self.nbr_export, self.nbr_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [self.nbr_asn, self.sp_bvi0, self.bgp_asn, self.nbr_pwd, self.vr_bgp_redistribute]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # check if vxoa 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def test_BridgeTransitEnableDisableImportAndVerifyRouteImport(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        self.step.genStep("Configure BGP on %s" % self.vrs_name[0])
        configVRBGP(self.vrs[0]['vr_sess'], self.bgp_on_vr)

        self.step.genStep("Configure BGP peer on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        self.step.genStep("Sleep 10 seconds")
        time.sleep(10)

        self.step.genStep("Verify BGP Peer [%s] State should be [%s]" % (self.nbr_ip, self.expected_state))
        self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.nbr_ip, self.expected_state)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify BGP learned routes with Enable Import checked")
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        vr_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.sp_bvi0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Disable 'Enable Import' for BGP PE-router type peer")
        if self.is_821x:
            rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[0])
            rt_map_in = 'bgp_%s_in' % str(self.nbr_ip).replace('.', '')
            rtmap_inbound[str(rt_map_in)] = {
                "map_type": "bgp-inbound",
                "prio": {
                    "10": {
                        "gms_marked": False,
                        "enabled": True,
                        "comment": "",
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "deny"
                        }
                    }
                }
            }
            self.step.genInfo("rtmap_inbound: %s" % rtmap_inbound)
            ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[0])
            self.step.genInfo("ret_bgp_in: %s" % ret_bgp_in)
        else:
            self.spsessions[0].execute("bgp neighbor %s import-disable" % self.nbr_ip)
        self.spsessions[0].execute("write memory")
        self.step.genStep("Sleep 45 seconds")
        time.sleep(45)

        self.step.genStep("Verify appliance not import any route(s) from this peer.")
        subnet_from_vr = self.BGPCli.getImportSubnet(self.spsessions[0], self.nbr_ip)
        assert_equal(0, len(subnet_from_vr))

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