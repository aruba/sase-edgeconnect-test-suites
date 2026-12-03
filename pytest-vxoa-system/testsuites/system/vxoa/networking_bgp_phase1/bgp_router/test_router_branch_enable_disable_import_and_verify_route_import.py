import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_router_common,
    pytest.mark.bgp_router_branch,
    pytest.mark.TestRouterBranchEnableDisableImportAndVerifyRouteImport
]
class TestRouterBranchEnableDisableImportAndVerifyRouteImport(TestCase):
    """
    vxoa-4429:Router - Branch - Enable Disable Enable Import and Verify routes import.

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['Site3-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR9-Site3', 'VR10-Site3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.s3_wan0 = self.tb_params['site3-ecv-wan0-ip']
        self.s3_lan0 = self.tb_params['site3-ecv-lan0-ip']
        self.vr9_g2 = self.tb_params['VR9-G2']
        self.vr10_g2 = self.tb_params['VR10-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 300
        self.bgp_router_ip = self.s3_wan0
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # BGP Branch on VR9
        self.vr9_ip = self.vr9_g2
        self.vr9_asn = 301
        self.vr9_import = 'enable'
        self.vr9_metric = 0
        self.vr9_type = 'Branch'
        # nbr export map refer to bug 32700
        # Route Export Policies for Branch should select all by default, 4294967295 is for all checked.
        self.vr9_export = 4294967295
        self.vr9_pwd = genRandomChar("alphabet", 8)
        # BGP Branch-transit on VR10
        self.vr10_ip = self.vr10_g2
        self.vr10_asn = 302
        self.vr10_import = 'enable'
        self.vr10_metric = 0
        self.vr10_type = 'PE-router'
        # nbr export map refer to bug 32700
        # Route Export Policies for PE-router should select only select(by default):
        #     "Locally configured"
        #     "Learned from a local BGP branch peer"
        #     "Learned from a local BGP branch-transit peer"
        # From 'show run' get 'bgp neighbor <redacted-ip> export-map d' is hex value d, need to convert to int
        self.vr10_export = int('d', 16)
        self.vr10_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_s3 = [
            [self.vr9_ip,self.vr9_asn,self.vr9_import,self.vr9_metric,self.vr9_type,self.vr9_export,self.vr9_pwd],
            [self.vr10_ip,self.vr10_asn,self.vr10_import,self.vr10_metric,self.vr10_type,self.vr10_export,self.vr10_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr9_asn, self.s3_wan0, self.bgp_asn, self.vr9_pwd, self.vr_bgp_redistribute],
            [self.vr10_asn, self.s3_lan0, self.bgp_asn, self.vr10_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def test_RouterBranchEnableDisableImportAndVerifyRouteImport(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Config BGP Peers Branch on wan0 & PE-router on lan0 on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr_on_s3)

        for num, nbr in enumerate(self.bgp_nbr_on_s3):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify BGP learned routes with Enable Import checked")
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        vr_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.s3_wan0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Disable 'Enable Import' for BGP Branch type peer")
        if self.is_821x:
            rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[0])
            rt_map_in = 'bgp_%s_in' % str(self.vr9_ip).replace('.', '')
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
            self.spsessions[0].execute("bgp neighbor %s import-disable" % self.vr9_ip)
        self.spsessions[0].execute("write memory")

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify Appliance does not learn any routes with Enable Import unchecked")
        subnet_from_vr9 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr9_ip)
        assert_equal(0, len(subnet_from_vr9))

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