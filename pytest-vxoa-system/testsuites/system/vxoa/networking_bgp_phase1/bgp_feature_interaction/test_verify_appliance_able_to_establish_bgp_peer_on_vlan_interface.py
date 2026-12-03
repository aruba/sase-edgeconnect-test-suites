import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestVerifyBGPWorkWithVLAN
]
class TestVerifyBGPWorkWithVLAN(DhcpHelpers, TestCase):
    """
    vxoa-24532: verify_appliance_able_to_establish_bgp_peer_on_vlan_interface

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
        self.vrs_name = ['VR10-Site3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.s3_wan0 = self.tb_params['site3-ecv-wan0-ip']
        self.s3_lan0 = self.tb_params['site3-ecv-lan0-ip']
        # lan0 vlan 2
        self.s3_vlan2 = self.tb_params['site3-ecv-vlan2-ip']
        self.vr10_g2 = self.tb_params['VR10-G2']
        self.vl2_g22 = self.tb_params['VR10-G2.2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 300
        self.bgp_router_ip = self.s3_wan0
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # BGP PE-router on VR10
        self.vr10_ip = self.vr10_g2
        self.vr10_asn = 302
        self.vr10_import = 'enable'
        self.vr10_metric = 0
        self.vr10_type = 'PE-router'
        # nbr export map refer to bug 32700, default value is 4294967295
        self.vr10_export = 4294967295
        self.vr10_pwd = genRandomChar("alphabet", 8)
        # BGP PE-router on LAN0 VLAN 2
        self.vl2_ip = self.vl2_g22
        self.vl2_asn = self.vr10_asn
        self.vl2_import = 'enable'
        self.vl2_metric = 0
        self.vl2_type = 'PE-router'
        # nbr export map refer to bug 32700, default value is 4294967295
        self.vl2_export = 4294967295
        self.vl2_pwd = genRandomChar("alphabet", 8)

        # BGP Peers
        self.bgp_nbr_on_s3 = [
            [self.vr10_ip,self.vr10_asn,self.vr10_import,self.vr10_metric,self.vr10_type,self.vr10_export,self.vr10_pwd],
            [self.vl2_ip,self.vl2_asn,self.vl2_import,self.vl2_metric,self.vl2_type,self.vl2_export,self.vl2_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr10_asn, self.s3_lan0, self.bgp_asn, self.vr10_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'

    def test_VerifyBGPWorkWithVLAN(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP on VR10 for Site3-ECV LAN0 VLAN 2")
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute("no service password-encryption")
        self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vl2_asn)
        self.vrs[0]['vr_sess'].execute("neighbor %s remote-as %s" % (self.s3_vlan2, self.bgp_asn))
        self.vrs[0]['vr_sess'].execute("neighbor %s password %s" % (self.s3_vlan2, self.vl2_pwd))
        self.vrs[0]['vr_sess'].execute("end")
        time.sleep(15)
        getVRBGP(self.vrs[0]['vr_sess'], self.vl2_asn)

        self.step.genStep("Config Site3-ECV LAN0 VLAN 2")
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0888') + ' /24 nexthop ' + lab_credentials.get('ip_0889') + ' vlan 2'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0888') + ' inbound-max-bw 0'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0888') + ' outbound-max-bw 1000'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0888') + ' security-mode 0'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0888') + ' zone 0'))
        self.spsessions[0].execute('wr m')
        time.sleep(15)

        self.step.genStep("Config BGP Peers on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr_on_s3)

        for num, nbr in enumerate(self.bgp_nbr_on_s3):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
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