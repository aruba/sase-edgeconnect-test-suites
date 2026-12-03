import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_bridge_common,
    pytest.mark.TestBridgeBranchConfigureBGPPeerWithPwd
]
class TestBridgeBranchConfigureBGPPeerWithPwd(TestCase):
    """
    vxoa-4339:Bridge - Branch - Configure BGP Branch peer with MD5 password.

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
        self.nbr_type = 'Branch'
        # nbr export map refer to bug 32700
        self.nbr_export = 4294967295
        self.nbr_pwd = ''
        # genRandomChar("alphabet", 8)
        self.bgp_nbr = [
            [self.nbr_ip, self.nbr_asn, self.nbr_import, self.nbr_metric, self.nbr_type, self.nbr_export, self.nbr_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [self.nbr_asn, self.sp_bvi0, self.bgp_asn, self.nbr_pwd, self.vr_bgp_redistribute]
        # Expected BGP Peer state
        self.expected_state = 'Established'

    def test_BridgeBranchConfigureBGPPeerWithPwd(self):
        self.step.genStep("Configure BGP on %s" % self.vrs_name[0])
        configVRBGP(self.vrs[0]['vr_sess'], self.bgp_on_vr)

        self.step.genStep("Configure BGP Branch peer with MD5 password")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        self.step.genStep("Verify BGP Peer [%s] State should be [%s]" % (self.nbr_ip, self.expected_state))
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.nbr_ip, self.expected_state)
        assert_true(ret)

        self.step.genStep("Verify 'show running-config' should NOT contain NBR password")
        output = self.spsessions[0].execute('show running-config')
        cfg = output.split('\r\n')
        no_bgp_nbr_pwd = True
        for i, row in enumerate(cfg):
            if 'bgp neighbor' in row.strip() and 'password' in row.strip():
                no_bgp_nbr_pwd = False
                self.step.genInfo("Found matched BGP NBR password: %s" % row.strip())
        self.step.genInfo("No BGP NBR password: %s" % no_bgp_nbr_pwd)
        assert_true(no_bgp_nbr_pwd)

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