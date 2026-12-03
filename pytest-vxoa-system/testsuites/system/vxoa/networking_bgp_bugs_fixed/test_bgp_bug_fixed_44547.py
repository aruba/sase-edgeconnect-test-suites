import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44547
]
class Test_BGP_Bug_Fixed_44547(TestCase):
    """
    VXOA-44986: When BGP is flapped, interface subnets for which the interface is down,
                are incorrectly advertised to peers.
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
        self.vrs_name = ['VR1-DC','VR2-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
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

        # Branch on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'Branch'
        self.vr2_export = 4294967295
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd],
            [self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.vr2_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2377')), (lab_credentials.get('ip_2433'))]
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
            },
            '1': {
                'asn': self.vr2_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_wan1, self.bgp_asn, self.vr2_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[1]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def test_BGP_Bug_Fixed_44547(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-44547 only affect 8.1.7+")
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

            self.step.genStep("Configure BGP-Branch type peer on DC-ECV lan0 to VR3-G1")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            wan1_subnet = re.findall(r'.*\.', self.dc_wan1)[0] + '0/24'
            self.step.genStep("Verify wan1 interface subnets [%s] should be advertised to peer VR1" % wan1_subnet)
            vr1_subnet_before = getVRRoutes(self.vrs[0]['vr_sess'])
            ret_before = self.BGPCli.verifySubnetExported([wan1_subnet], vr1_subnet_before)
            assert_true(ret_before)

            self.__flapInterface('wan1', 'down')

            self.step.genStep("BGP flap")
            self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr1_g2, wait_time=15)

            self.step.genStep("Sleep 60 seconds for BGP session flap")
            time.sleep(60)

            self.step.genStep("Verify BGP peer(on interface wan1) status is Active")
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr2_g2, self.expected_state[1])
            assert_true(ret)

            self.step.genStep("Verify wan1 interface subnets [%s] should NOT be advertised to peer VR1" % wan1_subnet)
            vr1_subnet_after = getVRRoutes(self.vrs[0]['vr_sess'])
            ret_after = self.BGPCli.verifySubnetNotExported([wan1_subnet], vr1_subnet_after['bgp'])
            assert_true(ret_after)

            self.__flapInterface('wan1', 'up')

    def __flapInterface(self, interface='wan1', state='down'):
        self.step.genStep("Change interface to be: %s" % interface)
        self.spsessions[0].execute('config term')
        if state == 'down':
            self.spsessions[0].execute('interface %s shutdown' %interface)
        else:
            self.spsessions[0].execute('no interface %s shutdown' % interface)
        time.sleep(5)
        self.step.genStep("Verify interface %s state to be %s" % (interface, state))
        output = self.spsessions[0].execute('show interface %s' % interface)
        if_state = re.findall(r'Link up:\s*(\w+)', output, re.M)[0]
        assert_equal(if_state.strip(), 'yes' if state=='up' else 'no')

    def __restoreInterfaces(self, interfaceName='wan1'):
        # self.step.genStep('Get interface rtr index')
        # if_rtr = self.__getRTRNumber(interfaceName)
        if_rtr = 'rtr4'
        self.step.genStep('Remove interface %s from Deployment' % interfaceName)
        self.spsessions[0].execute('no system router %s' %  if_rtr, timeout=60)
        time.sleep(10)
        self.step.genStep('Re-add interface %s to Deployment' % interfaceName)
        self.spsessions[0].execute('system router %s create interface %s wan' % (if_rtr, interfaceName), timeout=60)
        time.sleep(10)
        matched_str = 'system router %s ip' % if_rtr
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if matched_str in x]
        list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))
        self.spsessions[0].execute('write memory', timeout=60)
        time.sleep(60)

    def __rebootAppliance(self, sp=0):
        self.spsessions[sp].execute('wr m', timeout=60)
        time.sleep(30)
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genWarning("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(30)
            except Exception as e:
                self.step.genWarning("System shutdown initiated -- logging off. This will take a few minutes...reboot")
                break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            if self.beyond_817:
                self.__flapInterface('wan1', 'up')

                self.step.genStep("Remove those static subnet from VRs")
                for key in self.bgp_on_vr:
                    vr_name = self.vrs_name[int(key)]
                    vr_sess = self.vrs[int(key)]['vr_sess']
                    vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                    self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
                    configVRRoutes(vr_sess, vr_subnet, do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.beyond_817:
                self.step.genStep('Restore interface wan1')
                self.spsessions[0].execute('bgp disable')
                self.__restoreInterfaces('wan1')
                self.__rebootAppliance()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)