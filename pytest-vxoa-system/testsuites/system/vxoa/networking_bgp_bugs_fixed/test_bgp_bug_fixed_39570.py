import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_39570
]
class Test_BGP_Bug_Fixed_39570(TestCase):
    """
    VXOA-45142: bgp learned routes aren't showing NH properly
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
        self.vrs_name = ['VR1-DC', 'VR2-DC', 'VR3-DC', 'VR4-DC']
        #self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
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
        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'Branch-transit'
        self.vr2_export = 4294967295
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'PE-router'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch'
        self.vr4_export = 4294967295
        self.vr4_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd],
            [self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.vr2_pwd],
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr4_ip, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.vr4_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2377')), (lab_credentials.get('ip_2432')), (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_2484'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr1_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_wan0, self.bgp_asn, self.vr1_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[0]
            },
            '1': {
                'asn': self.vr2_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_wan1, self.bgp_asn, self.vr2_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[1]
            },
            '2': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_lan0, self.bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[2]
            },
            '3': {
                'asn': self.vr4_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.sp_lan1, self.bgp_asn, self.vr4_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[3]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def test_BGP_Bug_Fixed_39570(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        self.step.genStep("Remove Lan side")
        self.spsessions[0].execute('no system router rtr1', timeout=60)
        self.spsessions[0].execute('no system router rtr2', timeout=60)

        self.step.genStep("Config Lan side Without Next Hop")
        self.spsessions[0].execute('system router rtr1 create interface lan0 lan', timeout=60)
        self.spsessions[0].execute(('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.sp_lan0)
        self.spsessions[0].execute('system router rtr2 create interface lan1 lan', timeout=60)
        self.spsessions[0].execute(('system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.sp_lan1)
        self.spsessions[0].execute('wr m', timeout=60)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.__rebootAppliance()

        self.vrs = createSpecificVRInfo(self.vrs_name)

        for key in self.bgp_on_vr:
            vr_name = self.vrs_name[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet)

        self.step.genStep("Configure BGP Peers on four interfaces")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
            assert_true(ret)

        # self.step.genStep("Expect BGP-Learned routes from BGP peers should show with proper Next Hop.")
        # sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[0], 'bgp')
        # for i, row in enumerate(sp_subnet):
        #     subnet = row.strip().split(' ') if self.beyond_817 else row.strip().split(':')
        #     sn = filter(None, subnet)
        #     is_subnet = True if sn[0][:1].isdigit() else False
        #     if is_subnet:
        #         if sn[0].split('/')[0] == self.vr_static_routes[0]:
        #             self.step.genInfo("Found matched route: %s" % sn)
        #             assert_equal(sn[1], self.vr1_g2) if self.beyond_817 else assert_true(self.vr1_g2 in sn[1])
        #         elif sn[0].split('/')[0] == self.vr_static_routes[1]:
        #             self.step.genInfo("Found matched route: %s" % sn)
        #             assert_equal(sn[1], self.vr2_g2) if self.beyond_817 else assert_true(self.vr2_g2 in sn[1])
        #         elif sn[0].split('/')[0] == self.vr_static_routes[2]:
        #             self.step.genInfo("Found matched route: %s" % sn)
        #             assert_equal(sn[1], self.vr3_g1) if self.beyond_817 else assert_true(self.vr3_g1 in sn[1])
        #         elif sn[0].split('/')[0] == self.vr_static_routes[3]:
        #             self.step.genInfo("Found matched route: %s" % sn)
        #             assert_equal(sn[1], self.vr4_g1) if self.beyond_817 else assert_true(self.vr4_g1 in sn[1])
        #         else:
        #             # VXOA-27924: BGP nbr's /32 IP Address should NOT installed in the subnet table
        #             assert_true(sn[0].split('/')[0] not in [self.vr1_g2, self.vr2_g2, self.vr3_g1, self.vr4_g1])

        self.step.genStep('Remove BGP neighbor on Lan side interfaces')
        self.spsessions[0].execute('no bgp neighbor %s' % self.vr3_g1)
        self.spsessions[0].execute('no bgp neighbor %s' % self.vr4_g1)

        self.step.genStep('Disable BGP')
        self.spsessions[0].execute('bgp disable')
        time.sleep(15)

    def __rebootAppliance(self, sp=0):
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genInfo("System shutdown initiated -- logging off.")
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

    def __restoreInterfaces(self, sp=0):
        self.step.genStep('Restore Interfaces.')
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x, timeout=60), list(range(1,5))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x, timeout=60), cmds))
        self.spsessions[sp].execute('write memory', timeout=60)
        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.__restoreInterfaces()
            self.__rebootAppliance()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
