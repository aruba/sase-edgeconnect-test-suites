import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_48286
]
class Test_BGP_Bug_Fixed_48286(TestCase):
    """
    VXOA-50384: Automation task for VXOA-48286 BGP stops advertising OSPF-redistributed routes after AS number change;
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_names = ['DC-ECV']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vr_names = ['VR1-DC', 'VR3-DC']
        self.vrs = createSpecificVRInfo(self.vr_names)
        # TGs
        self.tg_names = ['dc-tg1', 'dc-tg3']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.pr_pwd = genRandomChar('alphabet', 8)
        # VRs BGP Variables
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr1_g2, 101, 'enable', 0, 'branch', 511, self.pr_pwd, 'enable', 100, 0, 30, 90, 33]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 101,
                'adv': ['static', 'connected'],
                'local_pref': 100,
                'metric': 33,
                'neighbor': [
                    [self.dc_wan0, 100, self.pr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '3131', 100, 33]
                ],
                'subnet': [(lab_credentials.get('ip_2377')), (lab_credentials.get('ip_0898'))]
            }
        }
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.dc_wan0,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 60, 8860],
                'adv_sp_to_ospf': ['enable', 2, 61, 8861],
                'adv_local_to_ospf': ['enable', 2, 62, 8862],
                'interfaces': [
                    ['lan0', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        self.ospf_on_vr = {
            '1': {
                'process_id': 10,
                'router_id': self.vr3_g1,
                'redistribute': [
                    ['static', 20, 8820],
                    ['connected', 21, 8821]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_0899')), ('255.255.255.0'), 10]
                ],
                'subnet': [(lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0910'))]
            }
        }
        # Expected BGP Peer state
        self.bgp_phase = 2
        self.expected_state = ['Established', 'Active']
        # VXOA
        self.beyond_819 = compareApplianceVersion(self.spsessions[0], '8.1.9')

    def __configBGPOnVR(self):
        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)

    def __configBGPOnSP(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sp_bgp = self.bgp_on_sp[str(key)]
            self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configBGP(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

    def __configOSPFOnVR(self):
        for key in self.ospf_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_ospf = self.ospf_on_vr[str(key)]
            self.step.genStep("Configure OSPF on VR: %s" % vr_name)
            configVROSPF(vr_sess, vr_ospf)

    def __configOSPFOnSP(self):
        for key in self.ospf_on_sp:
            sp = int(key)
            sp_ospf = self.ospf_on_sp[str(key)]
            self.step.genStep("Config OSPF on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configOSPF(sp, self.spsessions[sp], sp_ospf)

    def __exchangeWaitTime(self, wait_time=60):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def __verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            for key in self.bgp_on_sp:
                sp = str(key)
                self.step.genStep("Verify BGP state on appliance: %s" % self.sp_names[int(sp)])
                for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[int(sp)], nbr[0], exp_status)
                    assert_true(ret)

    def __verifyOSPFStatus(self):
        for key in self.ospf_on_sp:
            sp = int(key)
            self.step.genStep("Verify OSPF on appliance: %s" % self.sp_names[sp])
            time.sleep(60)
            ospf_summary = self.spsessions[sp].execute('show ospf summary')
            ospf_enable = re.findall(r'OSPF Enabled\s+:\s+(.\w+)', ospf_summary, re.M)[0]
            ospf_state = re.findall(r'OSPF State\s+:\s+(.*\w+)', ospf_summary, re.M)[0]
            self.step.genStep("OSPF State: %s, Expected: Up/Unknown/ERROR-NO-MAP" % ospf_state)
            assert_true(ospf_state.strip() in ['Up', 'Unknown', 'ERROR-NO-MAP'])
            if ospf_enable == 'true':
                exp_nbr_state = 'Full'
                ospf_neighbors = self.spsessions[sp].execute('show ospf neighbors')
                ospf_nbr_state = re.findall(r'Neighbor Operation Status\s+:\s+(.\w+)', ospf_neighbors, re.M)[0]
                self.step.genStep("OSPF Neighbors State: %s, Expected: %s" % (ospf_nbr_state, exp_nbr_state))
                assert_equal(ospf_nbr_state, exp_nbr_state)

    def test_BGP_Bug_Fixed_48286(self):
        if not self.beyond_819:
            self.step.genStep("The VXOA-48286 only affect 8.1.9+")
        else:
            self.__configBGPOnVR()
            self.__configBGPOnSP()

            # uncomment below to check after VXOA-50440 fixed
            self.spsessions[0].execute('bgp neighbor %s local-interface wan0' % self.vr1_g2)
            self.spsessions[0].execute('wr m')

            self.__configOSPFOnVR()
            self.__configOSPFOnSP()

            self.__exchangeWaitTime()

            self.__verifyBGPStatus()
            self.__verifyOSPFStatus()

            self.step.genStep(("Check VR1 routing table and make sure that bgp route " + lab_credentials.get('ip_0909') + "/24 is there."))
            self.vrs[0]['vr_sess'].execute("", timeout=60)
            time.sleep(20)
            ret_1 = self.vrs[0]['vr_sess'].execute(("sh ip route bgp | incl " + lab_credentials.get('ip_0909')), timeout=60)
            self.step.genInfo("ret_1: %s" % ret_1)
            assert_true((lab_credentials.get('ip_0909') + '/24') in str(ret_1))


            time.sleep(30)
            self.step.genStep(("Check VR3 routing table and make sure that ospf route " + lab_credentials.get('ip_0896') + "/24 is there."))
            ret_226 = self.vrs[1]['vr_sess'].execute(("sh ip route ospf | incl " + lab_credentials.get('ip_0896')), timeout=60)
            self.step.genInfo("ret_226: %s" % ret_226)
            assert_true((lab_credentials.get('ip_0896') + '/24') in str(ret_226))

            self.step.genStep(("Ping from TG1(" + lab_credentials.get('ip_0898') + ") to TG3(" + lab_credentials.get('ip_0910') + ") should be OK."))
            self.__verifyPingBetweenTGs()

            self.step.genStep("Change ASN 100 to 1000 on DC-ECV and VR1. Now eBGP config is changed with AS 1000")
            # Change BGP ASN to be 1000 on SP
            self.spsessions[0].execute('bgp disable')
            time.sleep(5)
            self.spsessions[0].execute('bgp asn 1000')
            self.spsessions[0].execute('bgp enable')
            self.spsessions[0].execute('wr m')
            # Change bgp neighbor asn on VR1 to be 1000
            self.vrs[0]['vr_sess'].execute("", timeout=60)
            self.vrs[0]['vr_sess'].execute("conf t", timeout=60)
            self.vrs[0]['vr_sess'].execute("router bgp 101", timeout=60)
            self.vrs[0]['vr_sess'].execute("neighbor %s remote-as 1000" % self.dc_wan0, timeout=60)
            self.vrs[0]['vr_sess'].execute("end", timeout=60)
            time.sleep(5)
            ret_bgp = self.vrs[0]['vr_sess'].execute("sh run | s router bgp", timeout=60)
            self.step.genInfo(ret_bgp)

            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)

            self.step.genStep("Expected SP should not stop advertising OSPF-redistributed routes after AS changed")
            self.step.genStep(("and make sure that route " + lab_credentials.get('ip_0909') + " is there in VR1 route table"))
            self.vrs[0]['vr_sess'].execute("", timeout=60)
            time.sleep(10)
            ret_232 = self.vrs[0]['vr_sess'].execute(("sh ip route bgp | incl " + lab_credentials.get('ip_0909')), timeout=60)
            self.step.genInfo("ret_232: %s" % ret_232)
            assert_true((lab_credentials.get('ip_0909') + '/24') in str(ret_232))

    def __verifyPingBetweenTGs(self):
        self.step.genStep("Ping from %s to %s" % (self.tg_names[0], self.tg_names[1]))
        self.tgs[0]['tgsess'].execute('killall -9 ping')
        self.tgs[1]['tgsess'].execute('killall -9 tcpdump')
        time.sleep(5)
        self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tgs[1]["datapath_ip"])
        time.sleep(5)
        self.step.genStep('Expected ping from tg1 to tg3 should be success.')
        ret2 = self.tgs[1]['tgsess'].execute('tcpdump -i eth1 icmp -c 10 -e')
        time.sleep(20)
        self.step.genInfo('tcpdump on tg3: %s' % str(ret2))
        assert_true((lab_credentials.get('ip_0898') + ' > dc-tg3') in str(ret2))
        assert_true(('dc-tg3 > ' + lab_credentials.get('ip_0898')) in str(ret2))
        assert_true(str(ret2).count('ICMP echo request') == 5 and str(ret2).count('ICMP echo reply') == 5)

        self.step.genStep("Kill ping on tg: %s" % self.tg_names[0])
        self.tgs[0]['tgsess'].execute('killall -9 ping')
        self.tgs[1]['tgsess'].execute('killall -9 tcpdump')

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Kill ping on tg: %s" % self.tg_names[0])
            self.tgs[0]['tgsess'].execute('killall -9 ping')
            self.tgs[1]['tgsess'].execute('killall -9 tcpdump')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('ospf disable')
                sess.execute('wr m')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)