import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44502
]
class Test_BGP_Bug_Fixed_44502(TestCase):
    """
    VXOA-45000: Default route received from BGP peer is removed from the routes table
                when a local default is 'auto-added'
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR3-DC']
        #self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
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
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2454'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_lan0, self.bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[0]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, 15)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                count1 = response.count("passThrough")
                act_count = count - count1
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if act_count == exp_count:
                    break
                time.sleep(10)
            assert_equal(act_count, exp_count)

    def test_BGP_Bug_Fixed_44502(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-44502 only affect 8.1.7+")
        else:
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep("Site2-ECV disable BGP")
            self.spsessions[1].execute('bgp disable', timeout=60)
            self.spsessions[1].execute('wr m', timeout=60)

            self.step.genStep("Remove interface wan1 and lan1")
            self.spsessions[0].execute('no system router rtr2', timeout=60)
            self.spsessions[0].execute('no system router rtr4', timeout=60)
            self.__rebootAppliance(0)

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

            self.step.genStep(("configured bgp peer to advertise 0.0.0.0/0 route"))
            configVRRoutes(self.vrs[0]['vr_sess'], ('0.0.0.0'))

            self.step.genStep("Config 'default-information originate' for BGP peer to distribute a default route")
            self.vrs[0]['vr_sess'].execute("", timeout=120)
            self.vrs[0]['vr_sess'].execute("conf t")
            self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vr3_asn)
            self.vrs[0]['vr_sess'].execute("default-information originate")
            self.vrs[0]['vr_sess'].execute("end")
            self.vrs[0]['vr_sess'].execute("write", timeout=120)
            time.sleep(15)

            self.step.genStep("Configure BGP-Branch type peer on DC-ECV lan0 to VR3-G1")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            self.step.genStep("Once this route appears in appliance's Route page.")
            vr3_import_1 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr3_g1)
            assert_true(('0.0.0.0/0') in vr3_import_1)

            self.__verifyDefaultRouteOnLocal()

            self.__configTunnels()

            self.__verifyDefaultRouteOnRemote()

            self.__addNewInterfaces()

            self.__verifyDefaultRouteOnLocal()

            self.__verifyDefaultRouteOnRemote()

    def __verifyDefaultRouteOnLocal(self, zero_route_count=1):
        self.step.genStep(("Verify expected BGP-Learned default route (0.0.0.0/0) on local appliance DC-ECV"))
        bgp_learned = self.BGPCli.getMaxSubnet(self.spsessions[0], 'bgp')
        local_ret = []
        for i, row in enumerate(bgp_learned):
            subnet = row.strip().split(' ')
            sn = [_f for _f in subnet if _f]
            if sn[0] == ('0.0.0.0/0'):
                local_ret.append(sn[0])
                self.step.genInfo("Found matched BGP-Learned route: %s" % sn)
        assert_equal(len(local_ret), zero_route_count)
        self.spsessions[0].execute('show subnet')
        self.spsessions[0].execute('show rtm rib')

    def __verifyDefaultRouteOnRemote(self, zero_route_count=1):
        self.step.genStep(("Verify expected Subnet Shared route (0.0.0.0/0) on remote appliance Site2-ECV"))
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
        subnet_shared = self.BGPCli.getMaxSubnet(self.spsessions[1], 'learned')
        remote_ret = []
        for i, row in enumerate(subnet_shared):
            subnet = row.strip().split(' ')
            sn = [_f for _f in subnet if _f]
            if sn[0] == ('0.0.0.0/0'):
                remote_ret.append(sn[0])
                self.step.genInfo("Found matched Subnet Shared route: %s" % sn)
        assert_equal(len(remote_ret), zero_route_count)

    def __addNewInterfaces(self):
        self.step.genStep("Add new interface Wan1/Lan1 to local appliance DC-ECV.")
        cmds = [
            'no system router rtr2',
            'no system router rtr4',
            'wr m',
            'system router rtr2 create interface lan1 lan',
            ('system router rtr2 ip ' + lab_credentials.get('ip_0907') + ' /24 nexthop ' + lab_credentials.get('ip_0908') + ' vlan 0'),
            ('system router rtr2 ip ' + lab_credentials.get('ip_0907') + ' inbound-max-bw 0'),
            ('system router rtr2 ip ' + lab_credentials.get('ip_0907') + ' outbound-max-bw 0'),
            ('system router rtr2 ip ' + lab_credentials.get('ip_0907') + ' security-mode 0'),
            'system router rtr4 create interface wan1 wan',
            ('system router rtr4 ip ' + lab_credentials.get('ip_0903') + ' /24 nexthop ' + lab_credentials.get('ip_0904') + ' vlan 0'),
            ('system router rtr4 ip ' + lab_credentials.get('ip_0903') + ' inbound-max-bw 0'),
            ('system router rtr4 ip ' + lab_credentials.get('ip_0903') + ' outbound-max-bw 2000'),
            ('system router rtr4 ip ' + lab_credentials.get('ip_0903') + ' security-mode 0'),
            'wr m'
        ]
        list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify Wan1 is Up")
        output = self.spsessions[0].execute('show interface wan1')
        wan1_state = re.findall(r'Link up:\s*(\w+)', output, re.M)[0]
        assert_equal(wan1_state.strip(), 'yes')

        self.step.genStep("Verify Lan1 is Up")
        output = self.spsessions[0].execute('show interface lan1')
        lan1_state = re.findall(r'Link up:\s*(\w+)', output, re.M)[0]
        assert_equal(lan1_state.strip(), 'yes')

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
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=60)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self):
        self.step.genStep('Remove all interfaces from Deployment')
        list(map(lambda x: self.spsessions[0].execute('no system router rtr%s' % x, timeout=60), list(range(1,5))))
        time.sleep(10)
        self.step.genStep('Re-add all interfaces to Deployment')
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))
        self.spsessions[0].execute('wr m', timeout=60)
        time.sleep(60)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            if self.beyond_817:
                self.step.genStep(('Remove the configured route 0.0.0.0 from VR'))
                configVRRoutes(self.vrs[0]['vr_sess'], ('0.0.0.0'), do_remove='remove')

                self.step.genStep('Close VRs.')
                clearAllVRInfo(self.vrs)

                self.__restoreInterfaces()
                self.__rebootAppliance()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)