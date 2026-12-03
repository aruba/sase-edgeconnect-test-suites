import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_46079
]
class Test_BGP_Bug_Fixed_46079(TestCase):
    """
    VXOA-46130: Tagged/Untagged VLANs static routes are advertised to BGP-PE neighbor even if they're in DOWN state.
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
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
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
        # BGP PE-router on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'PE-router'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Static routes on VR
        self.vr_static_routes = [(lab_credentials.get('ip_2455'))]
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
        # VLAN
        self.vlan_config = [
            ['lan0.10', 'rtr1', (lab_credentials.get('ip_0660')), (lab_credentials.get('ip_0661')), 10, 'GigabitEthernet1.10'],
            ['lan0.20', 'rtr1', (lab_credentials.get('ip_0689')), (lab_credentials.get('ip_0690')), 20, 'GigabitEthernet1.20']
        ]
        # User Subnets
        self.user_subnet = [
            [(lab_credentials.get('ip_2557') + '/24'), (lab_credentials.get('ip_0904'))],
            [(lab_credentials.get('ip_2571') + '/24'), (lab_credentials.get('ip_0661'))],
            [(lab_credentials.get('ip_2579') + '/24'), (lab_credentials.get('ip_0690'))]
        ]
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Active']
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond_8173 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def __configVLANOnVR(self):
        self.step.genStep("Config VLAN on %s" % self.vrs_name[0])
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute('conf t')
        for num, vlan in enumerate(self.vlan_config):
            self.vrs[0]['vr_sess'].execute('no interface %s' % vlan[5])
            self.vrs[0]['vr_sess'].execute('interface %s' % vlan[5])
            self.vrs[0]['vr_sess'].execute('description connect to %s %s' % (self.sp_name[0], vlan[0]))
            # NOTE: make sure to execute 'encapsulation dot1Q ...' before the 'ip address ...'
            self.vrs[0]['vr_sess'].execute('encapsulation dot1Q %s' % vlan[4])
            self.vrs[0]['vr_sess'].execute('no shut')
            self.vrs[0]['vr_sess'].execute(('ip address %s 255.255.255.0') % vlan[3])
            self.vrs[0]['vr_sess'].execute('exit')
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write mem', timeout=120)
        time.sleep(15)
        ret = self.vrs[0]['vr_sess'].execute('show run | section interface GigabitEthernet1')
        self.step.genInfo("\r\n" + ret + "\r\n")

    def __configVLANOnSP(self):
        self.step.genStep("Config VLAN on %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr1')
        self.spsessions[0].execute('system router rtr1 create interface lan0 lan')
        self.spsessions[0].execute(('system router rtr1 ip ' + lab_credentials.get('ip_0900') + ' /24 nexthop ' + lab_credentials.get('ip_0901') + ' vlan 0'))
        for num, vlan in enumerate(self.vlan_config):
            cmd = 'system router %s ip %s /24 nexthop %s vlan %s' % (vlan[1], vlan[2], vlan[3], vlan[4])
            self.spsessions[0].execute(cmd, timeout=60)
        time.sleep(5)

    def __configStaticRouteOnSp(self, act='add'):
        self.step.genStep("Config few static routes on appliance %s" % self.sp_name[0])
        for num, subnet in enumerate(self.user_subnet):
            sn = subnet[0]
            nh = subnet[1]
            self.spsessions[0].execute('no subnet %s' % sn)
            self.spsessions[0].execute('no subnet %s nexthop %s' % (sn, nh))
            if act == 'add':
                self.spsessions[0].execute('subnet %s nexthop %s' % (sn, nh))
                self.spsessions[0].execute('subnet %s nexthop %s advertize enable' % (sn, nh))
                if not self.beyond_8173:
                    self.spsessions[0].execute('subnet %s nexthop %s advertize-routing enable' % (sn, nh))
                else:
                    self.spsessions[0].execute('subnet %s nexthop %s advertize-bgp enable' % (sn, nh))
                self.spsessions[0].execute('subnet %s nexthop %s dir any' % (sn, nh))
        self.spsessions[0].execute('write mem', timeout=60)
        time.sleep(5)

    def test_BGP_Bug_Fixed_46079(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-44547 only affect 8.1.7+")
        else:
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.__configVLANOnVR()
            self.__configVLANOnSP()
            self.__configStaticRouteOnSp('add')

            self.__rebootAppliance()

            for key in self.bgp_on_vr:
                vr_name = self.vrs_name[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_bgp = self.bgp_on_vr[str(key)]
                vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                self.step.genStep("Configure BGP on VR: %s" % vr_name)
                configVRBGPEnhanced(vr_sess, vr_bgp)
                self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
                configVRRoutes(vr_sess, vr_subnet)

            self.step.genStep("Configure BGP on DC-ECV")
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
                assert_true(ret)

            self.step.genStep("Verify static route should be advertised to PE-router peer")
            sp_subnet = self.BGPCli.getSubnet(self.spsessions[0], subnet_type='configured', loops=3)
            time.sleep(10)
            vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2571')))
            ret = self.BGPCli.verifySubnetExported(sp_subnet, vr_subnet)
            assert_true(ret)

            self.__shutdownVLANInterface('yes')

            self.step.genStep("Sleep 60 seconds")
            time.sleep(60)

            self.step.genStep("Wait until we get Major Alarms Next-hop unreachable")
            for num in range(1, 10):
                output = self.spsessions[0].execute('sh alarms outstanding')
                if output.count('Next-hop unreachable') >= 2:
                    break
                else:
                    time.sleep(15)

            sp_subnet_down = [(lab_credentials.get('ip_2571') + '/24'), (lab_credentials.get('ip_2579') + '/24')]
            self.step.genStep("Verify static routes %s should be Down state" % sp_subnet_down)
            output = self.spsessions[0].execute('show subnet dump ipv4')
            rows = output.split("\r\n")
            for i, row in enumerate(rows):
                route_entry = row.strip()
                if route_entry.startswith(sp_subnet_down[0]) or route_entry.startswith(sp_subnet_down[1]):
                    self.step.genInfo("Matched route: %s" % route_entry)
                    assert_true('DOWN' in route_entry)

            self.step.genStep("Verify static route with Down State should NOT be advertised to PE-router peer")
            vr_subnet_after = getVRRoutes(self.vrs[0]['vr_sess'], exp_route=(lab_credentials.get('ip_2557')))
            ret_after = self.BGPCli.verifySubnetNotExported(sp_subnet_down, vr_subnet_after['bgp'])
            assert_true(ret_after)

            self.__shutdownVLANInterface('no')

    def __shutdownVLANInterface(self, opt='no'):
        self.step.genStep("Shutdown(%s) VLAN on %s" % (opt, self.vrs_name[0]))
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute('conf t')
        for num, vlan in enumerate(self.vlan_config):
            self.vrs[0]['vr_sess'].execute('interface %s' % vlan[-1])
            self.vrs[0]['vr_sess'].execute('shut' if opt=='yes' else 'no shut')
            self.vrs[0]['vr_sess'].execute('exit')
        self.vrs[0]['vr_sess'].execute('end')
        time.sleep(10)
        ret = self.vrs[0]['vr_sess'].execute('show run | section interface GigabitEthernet1')
        self.step.genInfo("\r\n" + ret + "\r\n")

    def __restoreInterfaces(self, interfaceName='lan0'):
        self.step.genStep('Remove interface %s from Deployment' % interfaceName)
        matched_str = 'system router rtr1'
        self.spsessions[0].execute('no %s' % matched_str, timeout=60)
        time.sleep(10)
        self.step.genStep('Re-add interface %s to Deployment' % interfaceName)
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if matched_str in x]
        list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))
        time.sleep(10)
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
        session.waitForAppliancesToReboot([self.spsessions[sp]], 240, 500, 90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            if self.beyond_817:
                self.step.genStep("Remove static subnet from VR")
                configVRRoutes(self.vrs[0]['vr_sess'], self.bgp_on_vr['0']['subnet'], do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.beyond_817:
                self.step.genStep('Restore interface lan0')
                self.spsessions[0].execute('bgp disable')
                self.__configStaticRouteOnSp('remove')
                self.__restoreInterfaces('lan0')
                self.__rebootAppliance()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)