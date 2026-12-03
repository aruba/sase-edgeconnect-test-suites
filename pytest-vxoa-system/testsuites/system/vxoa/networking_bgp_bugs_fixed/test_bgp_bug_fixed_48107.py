import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_48107
]
class Test_BGP_Bug_Fixed_48107(TestCase):
    """
    VXOA-50221: Automation task for VXOA-48107 BGP not advertising route to BGP neighbor
                when same route also learnt from that neighbor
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
        self.vr_names = ['VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vr_names)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 200
        self.bgp_router_ip = self.s2_wan0
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config_on_s2_ecv = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # Branch on wan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 200
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        self.vr8_export = 4294967295
        self.vr8_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_s2_ecv = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2811'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr8_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.s2_lan0, self.bgp_asn, self.vr8_pwd, 60, 180, 0]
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
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __configBGPonSP2(self):
        self.step.genStep("iBGP running between SP2 lan0 and VR8")
        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep(("VR8 advertise static route " + lab_credentials.get('ip_2811') + "/24 to SP2"))
            configVRRoutes(vr_sess, vr_subnet, next_hop=(lab_credentials.get('ip_0926')))

        self.step.genStep("Configure iBGP-Branch type peer on Site2-ECV lan0 to VR8-G1")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config_on_s2_ecv, self.bgp_nbr_on_s2_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state[0])
            assert_true(ret)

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

    def test_BGP_Bug_Fixed_48107(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-48107 only affect 8.1.7+")
        else:
            self.__configBGPonSP2()

            self.__configTunnels()

            route_x = (lab_credentials.get('ip_2811') + '/24 nexthop ' + lab_credentials.get('ip_0901'))
            self.step.genStep("SP1 config a static route %s" % route_x)
            if self.is_821x:
                self.spsessions[0].execute('subnet %s' % route_x, timeout=60)
                # subnet shared out permit local
                ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
                self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
                for key in ret_ss_out['custom_rtmap_to_subsh']['prio']:
                    if ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'local':
                        ret_ss_out['custom_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'permit'
                res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
                self.step.genInfo("res_ss_out: %s" % res_ss_out)
            else:
                self.spsessions[0].execute('subnet %s advertize enable' % route_x, timeout=60)
                self.spsessions[0].execute('subnet %s advertize-bgp enable' % route_x, timeout=60)
                self.spsessions[0].execute('subnet %s advertize-ospf enable' % route_x, timeout=60)
            self.spsessions[0].execute('wr m', timeout=60)

            self.step.genStep("Sleep 45 seconds")
            time.sleep(45)

            self.step.genStep(("Check SP2 learns " + lab_credentials.get('ip_2811') + "/24 from BGP peer and SP neighbor"))
            applianceCliToShell(self.spsessions[1])
            ret_150_cnt = self.spsessions[1].execute(("sc sh subnet | grep '" + lab_credentials.get('ip_2811') + "/24' | wc -l"))
            ret_150_out = self.spsessions[1].execute(("sc sh subnet | grep '" + lab_credentials.get('ip_2811') + "/24'"))
            applianceShellToCli(self.spsessions[1])
            assert_equal(int(ret_150_cnt), 2)
            rows = ret_150_out.splitlines()
            for sn in rows:
                if 'LRN_SPS' in sn.strip():
                    self.step.genStep(('It has ' + lab_credentials.get('ip_2811') + '/24 learned from SP1 with low metric 50 & AD 10'))
                    assert_equal(50, int(sn.strip().split()[1]))
                    x_str = 'LRN_SPS,%s' % self.dc_wan0
                    assert_true(x_str in sn.strip())
                elif 'LRN_BGP' in sn.strip():
                    self.step.genStep(('It has ' + lab_credentials.get('ip_2811') + '/24 learned from SP2 ibgp neighbor'))
                    x_str = ',%s' % self.vr8_g1
                    assert_true(x_str in sn.strip())

            self.step.genStep(("It is expected that SP2 advertise " + lab_credentials.get('ip_2811') + "/24 to VR8 (iBGP neighbor)"))
            self.vrs[0]['vr_sess'].execute("", timeout=60)

            cmd_r = ("sh ip bgp neighbors %s routes | incl " + lab_credentials.get('ip_2811')) % self.s2_lan0
            ret_r = self.vrs[0]['vr_sess'].execute(cmd_r)
            self.step.genInfo("ret_r: %s" % ret_r)
            assert_true((lab_credentials.get('ip_2811') + '/24') in str(ret_r))
            time.sleep(10)

            cmd_a = ("sh ip bgp neighbors %s advertised-routes | incl " + lab_credentials.get('ip_2811')) % self.s2_lan0
            ret_a = self.vrs[0]['vr_sess'].execute(cmd_a)
            self.step.genInfo("ret_a: %s" % ret_a)
            assert_true((lab_credentials.get('ip_2811') + '/24') in str(ret_a))

            cmd_b = ('sh ip bgp ' + lab_credentials.get('ip_2811'))
            ret_b = self.vrs[0]['vr_sess'].execute(("sh ip route | incl " + lab_credentials.get('ip_2811')))
            self.step.genInfo("ret_b: %s" % ret_b)
            # assert_true('<redacted-ip>/24' in str(ret_b))
            assert_true(str(ret_b).strip().startswith('S'))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            if self.beyond_817:
                self.step.genStep(('SP1 remove the static route ' + lab_credentials.get('ip_2811')))
                self.spsessions[0].execute(('no subnet ' + lab_credentials.get('ip_2811') + '/24 nexthop ' + lab_credentials.get('ip_0901')))
                self.spsessions[0].execute('wr m')
                self.step.genStep(('VR8 remove the static route ' + lab_credentials.get('ip_2811')))
                configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2811')), do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('bgp disable')
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)