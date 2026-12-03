import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.TestILRMBranchVerifyMD5Pwd
]
class TestILRMBranchVerifyMD5Pwd(TestCase):
    """
    vxoa-4133:ILRM - Branch - Verify md5 password and confirm password field works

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
        self.vrs_name = ['VR3-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.sp_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.vr_ip = self.tb_params['VR3-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.sp_wan0
        self.bgp_redistribute = 'enable'
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # BGP Peers
        self.nbr_ip = self.vr_ip
        self.nbr_asn = 103
        self.nbr_import = 'enable'
        self.nbr_metric = 0
        self.nbr_type = 'Branch'
        # nbr export map refer to bug 32700
        self.nbr_export = 4294967295
        self.nbr_pwd = genRandomChar("alphabet", 8)
        self.bgp_nbr = [
            [self.nbr_ip, self.nbr_asn, self.nbr_import, self.nbr_metric, self.nbr_type, self.nbr_export, self.nbr_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [self.nbr_asn, self.sp_lan0, self.bgp_asn, self.nbr_pwd, self.vr_bgp_redistribute]
        # Expected BGP Peer state
        self.expected_state = 'Established'

    def test_ILRMBranchVerifyMD5Pwd(self):
        self.step.genStep("Configure BGP on %s" % self.vrs_name[0])
        configVRBGP(self.vrs[0]['vr_sess'], self.bgp_on_vr)

        self.step.genStep("Configure BGP peer on LAN0 with neighbor type as BRANCH & MD5 password")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        self.step.genStep("Verify BGP Peer [%s] State should be [%s]" % (self.nbr_ip, self.expected_state))
        self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.nbr_ip, self.expected_state)

        self.step.genStep("Verify BGP MD5 password [%s] on VR." % self.nbr_pwd)
        output = getVRBGP(self.vrs[0]['vr_sess'], self.nbr_asn, 'full')
        exp_str = "neighbor %s password %s" % (self.sp_lan0, self.nbr_pwd)
        assert_true(exp_str in output)

        self.step.genStep("Verify BGP password [%s] on Appliance." % self.nbr_pwd)
        # For security reasons the md5 config password support has been changed,
        # So that it is not included in the output of cli: show running-config
        # pwd = self.BGPCli.getBGPPeerPwd(self.spsessions[0], self.nbr_ip)
        # We should use appliance rest api to get and verify bgp peer md5 password
        self.step.genInfo("Get BGP peer %s MD5 password by VXOA REST API" % self.nbr_ip)
        ret = applianceGetBySp(RestURL.BGP_CONFIG_NEIGHBOR, self.sps[0])
        self.step.genInfo("ret: %s" % ret)
        pwd = ret[str(self.nbr_ip)]['password']
        self.step.genInfo("pwd: %s" % pwd)
        assert_equal(pwd, self.nbr_pwd)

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