import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.cli.tunnelscli import *
import re
import time


class SystemVxoaBGPLocalASNTemp(object):
    """
    Steps of this template:
    1.Config BGP on VRs(config special static subnet if have any)
    2.Config BGP on SPs
    3.Config special user subnet if have any
    4.Enable subnet sharing and BGP redistribute
    5.Wait time for BGP exchange info
    6.Verify BGP/Peers status
    7.Verify BGP Advertise
    8.Modify BGP Configuration
    9.Verify BGP Behavior

    author: jhuang
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.step.genInfo('Testbed Params: %s' % self.tb_params)
        # Variables
        self.ecva_wan0 = self.tb_params['ecva-wan0-ip']
        self.ecva_lan0 = self.tb_params['ecva-lan0-ip']
        self.ecva_wan1 = self.tb_params['ecva-wan1-ip']
        self.ecva_lan1 = self.tb_params['ecva-lan1-ip']

        self.ecvc_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvc_lan0 = self.tb_params['ecvc-lan0-ip']
        self.ecvc_wan1 = self.tb_params['ecvc-wan1-ip']

        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']

        self.vr7_g2 = self.tb_params['VR7-G2']
        self.vr8_g2 = self.tb_params['VR8-G2']
        self.vr9_g1 = self.tb_params['VR9-G1']

        # SPs
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.sps = []

        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR7', 'sqabgp3-VR8', 'sqabgp3-VR9']

        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a_2_c', self.ecva_wan0, self.ecvc_wan0, 0],
            ['c_2_a', self.ecvc_wan0, self.ecva_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        self.tun_cli = TunnelsCli()

        # BGP-Phase: BGP-Phase1=0, BGP-Phase2=1, BGP-Phase3=2
        self.bgp_phase = 2
        self.nbr_types = ['branch', 'branch-transit', 'pe-router']
        self.nbr_map = [511, 431, 141]
        self.nbr_pwd = genRandomChar('alphabet', 8)
        self.nbr_states = ['Idle', 'Connect', 'Active', 'OpenSent', 'OpenConfirm', 'Established']
        # config: [bgp_enable, asn, router_id, adv_bgp_to_sp, adv_ospf_to_bgp, ospf_filter_tag]
        # neighbor:
        # [ip, asn, import, med, type, export_map, pwd, admin_status, local_pref, as_prepend_cnt, ka, hold, input_med]
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.ecva_wan0, 'enable', 'enable', 0],
                'neighbor': [
                    [self.vr1_g2, 100, 'enable', 0, 'pe-router', 141, self.nbr_pwd, 'enable', 100, 0, 30, 90, 20],
                    [self.vr2_g2, 102, 'enable', 0, 'branch', 511, self.nbr_pwd, 'enable', 100, 0, 30, 90, 30],
                    [self.vr3_g1, 103, 'enable', 0, 'branch-transit', 431, self.nbr_pwd, 'enable', 100, 0, 30, 90, 40]
                ],
                'subnet': [(lab_credentials.get('ip_2441') + '/32')]
            },
            '1': {
                'config': ['enable', 200, self.ecvc_wan0, 'enable', 'enable', 0],
                'neighbor': [
                    [self.vr7_g2, 207, 'enable', 0, 'branch', 511, self.nbr_pwd, 'enable', 100, 0, 30, 90, 55],
                    [self.vr8_g2, 208, 'enable', 0, 'branch-transit', 431, self.nbr_pwd, 'enable', 100, 0, 30, 90, 66]
                ],
                'subnet': [(lab_credentials.get('ip_2443') + '/32')]
            }
        }
        # neighbor: [neighbor_ip, remote-as, pwd, ka, hold, weight]
        # vr static subnet is use to check and verify bgp route adv by which neighbor
        self.subnet_on_vr_gw = {
            'sqabgp3-VR1': (lab_credentials.get('ip_1247')),
            'sqabgp3-VR2': (lab_credentials.get('ip_1247')),
            'sqabgp3-VR3': (lab_credentials.get('ip_1241')),
            'sqabgp3-VR4': (lab_credentials.get('ip_1241')),
            'sqabgp3-VR7': (lab_credentials.get('ip_1267')),
            'sqabgp3-VR8': (lab_credentials.get('ip_1267')),
            'sqabgp3-VR9': (lab_credentials.get('ip_1264'))
        }
        self.subnet_on_vr_nh = (lab_credentials.get('ip_1247'))
        # neighbor: [nbr_ip, remote-as, pwd, ka, hold, weight, route-map]
        # route-map: [route-map, community, as-path, local-preference, metric, tag, weight]
        self.bgp_on_vr = {
            '0': {
                'asn': 100,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 11,
                'neighbor': [
                    [self.ecva_wan0, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 11]
                ],
                'subnet': (lab_credentials.get('ip_2691'))
            },
            '1': {
                'asn': 102,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 21,
                'neighbor': [
                    [self.ecva_wan1, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '1:11 2:22 3:33', '', 100, 21]
                ],
                'subnet': (lab_credentials.get('ip_2714'))
            },
            '2': {
                'asn': 103,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 31,
                'neighbor': [
                    [self.ecva_lan0, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 31]
                ],
                'subnet': (lab_credentials.get('ip_2732'))
            },
            # '3': {
            #     'asn': 104,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 41,
            #     'neighbor': [
            #         [self.ecva_lan1, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 41]
            #     ],
            #     'subnet': '<redacted-ip>'
            # },
            '4': {
                'asn': 207,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 71,
                'neighbor': [
                    [self.ecvc_wan0, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 71]
                ],
                'subnet': (lab_credentials.get('ip_2962'))
            },
            '5': {
                'asn': 208,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 81,
                'neighbor': [
                    [self.ecvc_wan1, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 81]
                ],
                'subnet': (lab_credentials.get('ip_2970'))
            }
            # '6': {
            #     'asn': 209,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 91,
            #     'neighbor': [
            #         [self.ecvc_lan0, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 91]
            #     ],
            #     'subnet': '<redacted-ip>'
            # }
        }
        # ospf_on_sp: key is appliance session index
        # ospf: Enable/Disable OSPF
        # router_id: Router ID
        # adv_ospf_to_sp: Redistribute OSPF routes to Ecorg peers
        # adv_bgp_to_ospf: [Enable/Disable, Metric Type E1/E2, Metric, Tag]
        # adv_sp_to_ospf: [Enable/Disable, Metric Type E1/E2, Metric, Tag]
        # adv_local_to_ospf: [Enable/Disable, Metric Type E1/E2, Metric, Tag]
        # interfaces:
        # [if_name, area_id, cost, priority, admin_status, hello_int, dead_int, tt_delay, rt_int, auth, comment]
        # Auth could be: ['None'] / ['Text', 'Authentication Key'] / ['MD5','MD5 Key','MD5 Password']
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.ecva_lan1,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 65, 865],
                'adv_sp_to_ospf': ['enable', 2, 75, 875],
                'adv_local_to_ospf': ['enable', 2, 85, 885],
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            },
            '1': {
                'ospf': 'enable',
                'router_id': self.ecvc_lan0,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 66, 966],
                'adv_sp_to_ospf': ['enable', 2, 76, 976],
                'adv_local_to_ospf': ['enable', 2, 86, 986],
                'interfaces': [
                    ['lan0', (lab_credentials.get('ip_0005')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        # ospf_on_vr: key is vr session index
        # process_id: Process ID
        # router_id: Router ID
        # redistribute: [[Type, Metric, Tag]]
        # auth could be:
        # [area_id, 'None', 'Interface']
        # [area_id, 'Text', 'Key', 'Interface']
        # [area_id, 'MD5', 'Key', 'Pwd', 'Interface']
        # network: [[prefix, Netmask or Wildcard Mask, area_id]]
        # subnet: specific a unique static route just easy to confirm ospf redistribute or not
        self.ospf_on_vr = {
            '3': {
                'process_id': 1,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 44, 844]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1251')), ('0.0.0.255'), 10]
                ],
                'subnet': (lab_credentials.get('ip_2449'))
            },
            '6': {
                'process_id': 1,
                'router_id': self.vr9_g1,
                'redistribute': [
                    ['static', 54, 854]
                ],
                'auth': [
                    [20, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1265')), ('0.0.0.255'), 20]
                ],
                'subnet': (lab_credentials.get('ip_2450'))
            }
        }
        # flag to setup vr and sp at setup
        self.vr_and_sp_setup = 1
        # flag to reset vr and sp at teardown
        self.vr_and_sp_reset = 0
        # subnet shared matrix
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '1:234']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '5:678']
            }
        }

        # Overwrite init() to initialize variables
        self.init()

        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            # sp_version = getApplianceVersion(self.spsessions[0], 'full')
            # self.step.genInfo("VXOA version: %s" % sp_version)
        # VR session
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        # GMS REST
        self.gms_rest = GmsRest()
        # app_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.step.genInfo(app_data)
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # VXOA
        self.beyond_8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond_8196 = True if self.beyond_8200 else compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.step.genInfo("beyond_8196: %s, beyond_8200: %s" % (self.beyond_8196, self.beyond_8200))
        if not self.beyond_8196:
            self.step.genWarning(("Tag BGP Community feature is only supported on VXOA " + lab_credentials.get('ip_0361') + "+"))
            sys.exit(0)
        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def before(self):
        pass

    def createTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
            for tn in self.tunnels:
                if tn[-1] == sp:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    # sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for sp, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[sp]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_names[sp]))
            self.tun_cli.verifyTunnelsUpCount(sess, exp_count, loops=30, interval=10, passthroughinclude=False)

    def configBGPOnVR(self):
        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            vr_gw = self.subnet_on_vr_gw[str(vr_name)]
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a static route [%s next-hop %s] on VR: %s" % (vr_subnet, vr_gw, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_gw)

    def configBGPOnSP(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sp_bgp = self.bgp_on_sp[str(key)]
            self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configBGP(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

    def configOSPFOnVR(self):
        for key in self.ospf_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_ospf = self.ospf_on_vr[str(key)]
            vr_subnet = self.ospf_on_vr[str(key)]['subnet']
            vr_gw = self.subnet_on_vr_gw[str(vr_name)]
            self.step.genStep("Configure OSPF on VR: %s" % vr_name)
            configVROSPF(vr_sess, vr_ospf)
            self.step.genStep("Config a static route [%s next-hop %s] on VR: %s" % (vr_subnet, vr_gw, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_gw)

    def configOSPFOnSP(self):
        for key in self.ospf_on_sp:
            sp = int(key)
            sp_ospf = self.ospf_on_sp[str(key)]
            self.step.genStep("Config OSPF on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configOSPF(sp, self.spsessions[sp], sp_ospf)

    def configSubnetOnSP(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sn = self.bgp_on_sp[str(key)]['subnet']
            is_821x = compareApplianceVersion(self.spsessions[sp], (lab_credentials.get('ip_0368')))
            for subnet in sn:
                self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                self.spsessions[sp].execute('no subnet %s' % subnet)
                time.sleep(2)
                if is_821x:
                    self.spsessions[sp].execute('subnet %s' % subnet)
                else:
                    self.spsessions[sp].execute('subnet %s advertize enable' % subnet)
                    self.spsessions[sp].execute('subnet %s advertize-bgp enable' % subnet)
                    self.spsessions[sp].execute('subnet %s advertize-ospf enable' % subnet)

    def configSubnetSharedOnSP(self):
        for key in self.subnet_shared_matrix:
            ssm = self.subnet_shared_matrix[str(key)]
            sp = int(key)
            sess = self.spsessions[sp]
            self.step.genStep("Config subnet shared on appliance: %s" % self.sp_names[sp])

            self.step.genStep("%s 'Use shared subnet information'" % ssm['adv_subnet'])
            sess.execute("system auto-subnet %s" % ssm['adv_subnet'])

            self.step.genStep("%s 'Automatically advertise local LAN subnets'" % ssm['adv_local_lan'])
            sess.execute("system auto-subnet add-local-lan %s" % ssm['adv_local_lan'])
            self.step.genStep("%s 'Automatically advertise local WAN subnets'" % ssm['adv_local_wan'])
            sess.execute("system auto-subnet add-local-wan %s" % ssm['adv_local_wan'])

            is_821x = compareApplianceVersion(sess, (lab_credentials.get('ip_0368')))
            if is_821x:
                bgp_flag = 'permit' if ssm['adv_bgp'] == 'enable' else 'deny'
                ospf_flag = 'permit' if ssm['adv_ospf'][0] == 'enable' else 'deny'
                self.step.genStep("Config 'Redistribute routes to SD-WAN Fabric' on %s" % self.sp_names[sp])
                # By CLI with custom custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:%s' % bgp_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:%s' % ospf_flag)
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')
            else:
                self.step.genStep("%s 'Redistribute learned BGP routes to SP peers'" % ssm['adv_bgp'])
                sess.execute('system auto-subnet bgp-redistribute %s' % ssm['adv_bgp'])

                self.step.genStep("%s 'Redistribute OSPF routes to Ecorg peers'" % ssm['adv_ospf'][0])
                sess.execute('system auto-subnet ospf-redistribute %s' % ssm['adv_ospf'][0])
                sess.execute('system auto-subnet ospf-redistribute metric %s' % ssm['adv_ospf'][1])
                sess.execute('system auto-subnet ospf-redistribute filter %s' % ssm['adv_ospf'][2])

            self.step.genStep("%s 'Include BGP Local ASN to routes sent to SD-WAN Fabric'" % ssm['adv_local_asn'])
            adv_asn_x = 'no' if ssm['adv_local_asn'] == 'disable' else ''
            sess.execute('%s system auto-subnet add-local-asn' % adv_asn_x)

            self.step.genStep("%s 'Tag BGP Communities to routes sent to SD-WAN Fabric'" % ssm['adv_bgp_community'][0])
            adv_comm_x = 'no' if ssm['adv_bgp_community'][0] == 'disable' else ''
            # adv_comm_y = 'add-lcl-communities' if not self.beyond_8200 else 'add-local-communities'
            adv_comm_y = 'add-lcl-communities'
            sess.execute('%s system auto-subnet %s' % (adv_comm_x, adv_comm_y))
            sess.execute('system auto-subnet local-communities %s' % ssm['adv_bgp_community'][1])
            sess.execute('wr m')
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def exchangeWaitTime(self, wait_time=30):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            for sp, name in enumerate(self.sp_names):
                self.step.genStep("Verify BGP state on appliance: %s" % name)
                for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], exp_status)
                    assert_true(ret)

    def verifyOSPFStatus(self):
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

    def modifySubnetSharedSettings(self):
        pass

    def verifyTagBGPCommunities(self):
        pass

    def verifyIncludeBGPLocalASN(self):
        pass

    def additionalTestingAndValidation(self):
        pass

    def verifyAdvertisedRouteCommunityAndASN(self, adv_route, exp_comm='', exp_asn='', verify_comm=1, verify_asn=1):
        """
        sqabgp3-VR9#sh ip bgp <redacted-ip>/32 bestpath | tee /append -
        BGP routing table entry for <redacted-ip>/32, version 105
        Paths: (1 available, best #1, table default)
        Flag: 0x880
          Not advertised to any peer
          Refresh Epoch 1
          200 102 100
            <redacted-ip> from <redacted-ip> (<redacted-ip>)
              Origin IGP, metric 30, localpref 100, valid, external, best
              Community: 5:55 6:666 7:7777 5678:9012
              rx pathid: 0, tx pathid: 0x0
        :param adv_route:  best path info as above output
        :param exp_comm: '5:55,6:666,7:7777,5678:9012'
        :param exp_asn: '200 102 100'
        :return: True
        """
        # self.step.genInfo("adv_route: %s" % adv_route)
        self.step.genInfo("exp_comm: %s, exp_asn: %s" % (exp_comm, exp_asn))
        self.step.genInfo("verify_comm: %s, verify_asn: %s" % (verify_comm, verify_asn))
        rows = adv_route.splitlines()
        act_comm = ''
        act_asn = ''
        for num, line_str in enumerate(rows):
            if line_str.strip().startswith('Community:'):
                act_comm = rows[num].strip()
            elif line_str.strip().startswith('Refresh Epoch'):
                act_asn = rows[num+1].strip()
        self.step.genInfo("act_comm: %s, act_asn: %s" % (act_comm, act_asn))
        if exp_comm == 1:
            community_list = exp_comm.split(',')
            for comm in community_list:
                if verify_comm == 1:
                    assert_true(comm in act_comm)
                else:
                    assert_true(comm not in act_comm)
        if exp_asn == 1:
            asn_list = exp_asn.split(' ')
            for asn in asn_list:
                if verify_asn == 1:
                    assert_true(asn in act_asn)
                else:
                    assert_true(asn not in act_asn)

    def systemVxoaBGPLocalASNTemp(self):
        self.before()

        if self.vr_and_sp_setup == 1:
            self.configSubnetOnSP()
            self.configSubnetSharedOnSP()
            self.configBGPOnVR()
            self.configBGPOnSP()
            self.configOSPFOnVR()
            self.configOSPFOnSP()
            self.createTunnels()

            self.exchangeWaitTime(60 if self.is_821x else 30)
            self.verifyBGPStatus()
            self.verifyOSPFStatus()
        else:
            self.step.genInfo('VR and SP initialization are skipped')
            time.sleep(15)

        self.modifySubnetSharedSettings()
        time.sleep(15)
        self.verifyTagBGPCommunities()
        self.verifyIncludeBGPLocalASN()

        self.additionalTestingAndValidation()

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            if self.vr_and_sp_reset == 0:
                self.step.genInfo('VR and SP reset are skipped')
            else:
                self.step.genStep("Remove static route from VRs")
                for key in self.bgp_on_vr:
                    vr_name = self.vr_names[int(key)]
                    vr_sess = self.vrs[int(key)]['vr_sess']
                    vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                    vr_gw = self.subnet_on_vr_gw[str(vr_name)]
                    self.step.genStep("Remove static route [%s next-hop %s] from VR: %s" % (vr_subnet, vr_gw, vr_name))
                    configVRRoutes(vr_sess, vr_subnet, vr_gw, 'remove')

                self.step.genStep("Remove static route from SPs")
                for key in self.bgp_on_sp:
                    sp = int(key)
                    sn = self.bgp_on_sp[str(key)]['subnet']
                    for subnet in sn:
                        self.step.genStep("Remove static route [%s] from appliance: %s" % (subnet, self.sp_names[sp]))
                        self.spsessions[sp].execute('no subnet %s' % subnet)

                self.step.genStep('Disable BGP and OSPF.')
                for sess in self.spsessions:
                    sess.execute('bgp disable')
                    sess.execute('ospf disable')
                    sess.execute('wr m')

                if len(self.tunnels) > 0:
                    self.step.genStep("Remove tunnels")
                    deleteTunnel(self.spsessions, wait_time=15)

            if len(self.vr_names) > 0:
                self.step.genStep('Close VRs.')
                clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)