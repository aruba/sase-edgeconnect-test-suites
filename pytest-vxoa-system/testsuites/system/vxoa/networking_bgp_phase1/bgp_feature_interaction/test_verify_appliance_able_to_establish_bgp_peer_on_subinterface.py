import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import DhcpHelpers
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.bgp_phase1_mini,
    pytest.mark.TestVerifyBGPWorkWithSubInterface
]
class TestVerifyBGPWorkWithSubInterface(DhcpHelpers, TestCase):
    """
    vxoa-24533: verify_appliance_able_to_establish_bgp_peer_on_subinterface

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
        self.vr10_g2 = self.tb_params['VR10-G2']
        # sub interface on lan0
        self.sub_ip = re.findall(r'.*\.', self.s3_lan0)[0] + '253'
        self.sub_nh = self.vr10_g2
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

        # BGP Peers
        self.bgp_nbr_on_s3 = [
            [self.vr10_ip,self.vr10_asn,self.vr10_import,self.vr10_metric,self.vr10_type,self.vr10_export,self.vr10_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr10_asn, self.sub_ip, self.bgp_asn, self.vr10_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def test_VerifyBGPWorkWithSubInterface(self):
        self.step.genStep("Config Sub Interface for LAN0 on %s" % self.sp_name[0])
        self.spsessions[0].execute('system router rtr2 ip %s /24 nexthop %s vlan 0' % (self.sub_ip, self.sub_nh))
        self.spsessions[0].execute('system router rtr2 ip %s inbound-max-bw 0' % self.sub_ip)
        self.spsessions[0].execute('system router rtr2 ip %s outbound-max-bw 1000' % self.sub_ip)
        self.spsessions[0].execute('system router rtr2 ip %s security-mode 0' % self.sub_ip)
        self.spsessions[0].execute('write mem', timeout=60)
        time.sleep(10)

        self.step.genStep("Verify Sub Interface is Up")
        ret = self.spsessions[0].execute('sh interfaces lan0', timeout=60)
        self.step.genInfo(ret)
        assert_true(self.sub_ip in ret)

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Config BGP Peers on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr_on_s3)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        for num, nbr in enumerate(self.bgp_nbr_on_s3):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

    def __rebootAppliance(self, sp=0):
        self.spsessions[sp].execute('write memory', timeout=60)
        time.sleep(60)
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genStep("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(30)
            except Exception as e:
                self.step.genInfo("The system is going down for reboot NOW!")
                break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Remove BGP neighbor for sub interface and Disable BGP')
            self.spsessions[0].execute('no bgp neighbor %s' % self.vr10_ip)
            self.spsessions[0].execute('bgp disable')

            self.step.genStep('Remove Sub Interface and Restore Interfaces')
            list(map(lambda x: self.spsessions[0].execute('no system router rtr%s' % x, timeout=60), list(range(1, 5))))
            cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))
            self.spsessions[0].execute('wr m', timeout=60)

            self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)