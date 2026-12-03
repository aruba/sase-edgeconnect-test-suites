import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
import time


class SystemVxoaBGPPhaseThreeTemp(FlowsHelpers, object):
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
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # Variables
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.s2_wan1 = self.tb_params['site2-ecv-wan1-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # SPs
        self.sp_names = ['DC-ECV', 'Site2-ECV']
        self.sps = []
        # VRs
        self.vr_names = ['VR3-DC','VR4-DC','VR2-DC','VR8-Site2']
        # BGP-Phase: BGP-Phase1=0, BGP-Phase2=1, BGP-Phase3=2
        self.bgp_phase = 2
        self.bgp_enable = 'enable'
        self.adv_ospf_to_bgp = 'enable'
        self.bgp_states = ['Idle', 'Connect', 'Active', 'OpenSent', 'OpenConfirm', 'Established']
        # BGP Peers
        # Default export_map value:
        # DC-ECV (config) # bgp neighbor <redacted-ip> export-map ?
        # <Custom bit map of permitted routes to export>
        # 1-Lcl,2-Shared,4-BGPBr,8-BGPTr,16-BGPPe,32-RemBGP,64-RemBGPTr,128-OSPF,256-RemOSPF
        # branch=511, 1+2+4+8+16+32+64+128+256
        # branch-transit=431, 1+2+4+8+(0)+32+(0)+128+256
        # pe-router=141, 1+(0)+4+8+(0)+(0)+(0)+128+(0)
        self.peer_type = ['branch', 'branch-transit', 'pe-router']
        self.peer_map = [511, 431, 141]
        self.peer_pwd = genRandomChar('alphabet', 8)
        # VRs BGP Variables
        self.vr_bgp_adv = ['static']
        self.vr_x_route = (lab_credentials.get('ip_2963'))
        self.sp_x_route = '%s/16' % self.vr_x_route
        # config: [bgp_enable, asn, router_id, adv_bgp_to_sp, adv_ospf_to_bgp]
        # neighbor:
        # [ip, asn, import, med, type, export_map, pwd, admin_status, local_pref, as_prepend_cnt, ka, hold, input_med]
        self.bgp_on_sp = {
            # '0': {
            #     'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
            #     'neighbor': [
            #         [self.vr3_g1, 100, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 20],
            #         [self.vr4_g1, 100, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 30],
            #         [self.vr2_g2, 102, 'enable', 0, 'pe-router', 141, self.peer_pwd, 'enable', 100, 0, 30, 90, 40]
            #     ],
            #     'subnet': ['<redacted-ip>/32']
            # },
            # '1': {
            #     'config': ['enable', 200, self.s2_wan0, 'enable', 'enable'],
            #     'neighbor': [
            #         [self.vr8_g1, 208, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 25]
            #     ],
            #     'subnet': ['<redacted-ip>/32']
            # }
        }
        # neighbor: [nbr_ip, remote-as, pwd, ka, hold, weight, route-map]
        # route-map: [route-map, community, as-path, local-preference, metric, tag, weight]
        self.bgp_on_vr = {
            # '0': {
            #     'asn': 100,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 20,
            #     'neighbor': [
            #         [self.dc_lan0, 100, self.peer_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 20]
            #     ],
            #     'subnet': self.vr_x_route
            # },
            # '1': {
            #     'asn': 100,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 30,
            #     'neighbor': [
            #         [self.dc_lan1, 100, self.peer_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 30]
            #     ],
            #     'subnet': self.vr_x_route
            # },
            # '2': {
            #     'asn': 102,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 40,
            #     'neighbor': [
            #         [self.dc_wan1, 100, self.peer_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 40]
            #     ],
            #     'subnet': self.vr_x_route
            # },
            # '3': {
            #     'asn': 208,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 25,
            #     'neighbor': [
            #         [self.s2_lan0, 200, self.peer_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 25]
            #     ],
            #     'subnet': self.vr_x_route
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
            # '0': {
            #     'ospf': 'enable',
            #     'router_id': self.dc_wan0,
            #     'adv_ospf_to_sp': 'enable',
            #     'adv_bgp_to_ospf': ['enable', 2, 60, 8860],
            #     'adv_sp_to_ospf': ['enable', 2, 61, 8861],
            #     'adv_local_to_ospf': ['enable', 2, 62, 8862],
            #     'interfaces': [
            #         ['lan1', '<redacted-ip>', 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
            #     ]
            # }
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
            # '1': {
            #     'process_id': 1,
            #     'router_id': self.vr4_g1,
            #     'redistribute': [
            #         ['static', 20, 8830]
            #     ],
            #     'auth': [
            #         [10, 'None', 'GigabitEthernet1']
            #     ],
            #     'network': [
            #         ['<redacted-ip>', '0.0.0.255', 10]
            #     ],
            #     'subnet': self.vr_x_route
            # }
        }
        self.ospf_setup = 0
        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            # ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            # ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # Set flag to check if needed to initialize and/or rest VR and SP
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1

        # support_821x
        self.support_821x = True

        # Overwrite init() to initialize variables
        self.init()
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.sp_version = getApplianceVersion(self.spsessions[0], 'full')
        # VR session
        if len(self.vr_names) > 0:
            self.step.genInfo("SSH to VR FROM: "+ time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
            self.vrs = createSpecificVRInfo(self.vr_names)
            self.step.genInfo("SSH to VR TO: " + time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
        # BGP Cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # VXOA
        self.beyond_8194 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0359')))
        self.beyond_8173 = True if self.beyond_8194 else compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
        self.beyond_817 = True if self.beyond_8173 else compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.step.genInfo("beyond_817: %s, beyond_8194: %s" % (self.beyond_817, self.beyond_8194))
        # Admin Distance
        # 8.1.7.x with default AD
        ad_cfg_817d = {
            "sub_shared_bgp": 20,
            "local": 1,
            "bgp_br": 20,
            "bgp_tr": 20,
            "bgp_pe": 25,
            "ospf": 20,
            "sub_shared": 10,
            "sub_shared_ospf": 20
        }
        # 8.1.9.x with modified AD
        ad_cfg_819m = {
            "ebgp": 25,
            "ospf": 20,
            "sub_shared": 10,
            "sub_shared_ospf": 20,
            "ibgp": 20,
            "sub_shared_bgp": 20,
            "local": 1
        }
        # <redacted-ip>+ with default AD
        ad_cfg_819d = {
            "ebgp": 20,
            "ospf": 110,
            "sub_shared": 10,
            "sub_shared_ospf": 15,
            "ibgp": 200,
            "sub_shared_bgp": 15,
            "local": 1
        }
        for sp, name in enumerate(self.sp_names):
            ad_cfg = ad_cfg_819m if self.beyond_8194 else ad_cfg_817d
            self.step.genStep("Appliance %s config Admin Distance to be: %s " % (name, ad_cfg))
            appliancePostBySp(RestURL.ADMIN_DISTANCE, ad_cfg, self.sps[sp])
        self.subnet_on_vr_gw = {
            'VR1-DC': (lab_credentials.get('ip_0901')),
            'VR2-DC': (lab_credentials.get('ip_0908')),
            'VR3-DC': (lab_credentials.get('ip_0895')),
            'VR4-DC': (lab_credentials.get('ip_0904')),
            'VR6-Site2': (lab_credentials.get('ip_0922')),
            'VR7-Site2': (lab_credentials.get('ip_0922')),
            'VR8-Site2': (lab_credentials.get('ip_0919'))
        }
        self.subnet_on_sp_nh = [(lab_credentials.get('ip_0895')), (lab_credentials.get('ip_0919'))]
        self.subnet_on_vr_nh = (lab_credentials.get('ip_0901'))

        # Check if VXOA 8.2.1.x
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.beyond_8303 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0372')))

    def before(self):
        pass

    def createTunnels(self):
        if len(self.tunnels) > 0:
            # Delete all exist tunnels
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)
            # Create new ones
            for sp, sess in enumerate(self.spsessions):
                self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
                for tn in self.tunnels:
                    if tn[-1] == sp:
                        sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                        sess.execute("interface tunnel %s admin up" % tn[0])
            # Tunnels are created and up/active
            for sp, sess in enumerate(self.spsessions):
                exp_name = self.sp_names[sp]
                exp_count = self.tunnels_count[sp]
                self.step.genStep(
                    "Verify tunnels are created and up/active on %s, Expected: %s" % (exp_name, exp_count))
                enough_tunnels = False
                for i in range(1, 11):
                    sess.execute("no cli session paging enable")
                    response = sess.execute("show tunnel summary")
                    count1 = response.count("Up - ")
                    count2 = response.count("passThrough_")
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                    if count >= exp_count:
                        enough_tunnels = True
                        break
                    time.sleep(15)
                assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def configBGPOnVR(self):
        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            vr_gw = self.subnet_on_vr_gw[str(vr_name)]
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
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
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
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
            nh = self.subnet_on_sp_nh[int(key)]
            self.spsessions[sp].execute('no subnet %s' % self.sp_x_route)
            self.spsessions[sp].execute('no subnet %s nexthop %s' % (self.sp_x_route, nh))
            for subnet in sn:
                self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                if self.is_821x:
                    if self.bgp_phase == 0:
                        self.spsessions[sp].execute('no subnet %s' % subnet)
                        self.spsessions[sp].execute('subnet %s' % subnet)
                    else:
                        self.spsessions[sp].execute('no subnet %s nexthop %s' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s metric 50' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s dir any' % (subnet, nh))
                else:
                    if self.bgp_phase == 0:
                        self.spsessions[sp].execute('no subnet %s' % subnet)
                        time.sleep(5)
                        self.spsessions[sp].execute('subnet %s advertize enable' % subnet)
                        self.spsessions[sp].execute('subnet %s advertize-bgp enable' % subnet)
                        self.spsessions[sp].execute('subnet %s advertize-ospf enable' % subnet)
                    else:
                        self.spsessions[sp].execute('no subnet %s nexthop %s' % (subnet, nh))
                        time.sleep(5)
                        self.spsessions[sp].execute('subnet %s nexthop %s' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize enable' % (subnet, nh))
                        if not self.beyond_8173:
                            self.spsessions[sp].execute('subnet %s nexthop %s advertize-routing enable' % (subnet, nh))
                        else:
                            self.spsessions[sp].execute('subnet %s nexthop %s advertize-bgp enable' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s advertize-ospf enable' % (subnet, nh))
                        self.spsessions[sp].execute('subnet %s nexthop %s dir any' % (subnet, nh))

    def enableSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_names[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically advertise local subnets' on %s" % (status, self.sp_names[sp]))
            configLocalSubnetsSharing(sess, status)
            if self.is_821x:
                set_flag = 'permit' if status == 'enable' else 'deny'
                self.step.genStep("Redistribute routes to SD-WAN Fabric %s BGP on %s" % (set_flag, self.sp_names[sp]))
                # By CLI with custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:%s' % set_flag)
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')
            else:
                self.step.genStep("%s 'Redistribute BGP routes to Ecorg peers' on %s" % (status, self.sp_names[sp]))
                sess.execute('system auto-subnet bgp-redistribute %s' % status)
                self.step.genStep("%s 'Redistribute OSPF routes to Ecorg peers' on %s" % (status, self.sp_names[sp]))
                sess.execute('system auto-subnet ospf-redistribute %s' % status)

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
                    exp_ss = 'Admin Down' if nbr[7] == 'disable' else exp_status
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_ss))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], exp_ss)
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

    def verifyBGPAdvertise(self):
        pass

    def verifyOSPFAdvertise(self):
        pass

    def modifyBGPConfig(self):
        pass

    def verifyBGPBehavior(self):
        pass

    def modifyOSPFConfig(self):
        pass

    def verifyOSPFBehavior(self):
        pass

    def systemVxoaBGPPhaseThreeTemp(self):
        if not self.beyond_817:
            self.step.genWarning("BGP Phase 3 is supported on 8.1.7+")
        else:
            if self.is_821x and not self.support_821x:
                self.step.genInfo("This case is not supported on VXOA 8.2.1.x")
            else:
                self.before()

                if self.vr_and_sp_setup == 1:
                    self.configSubnetOnSP()
                    self.enableSubnetSharing()
                    self.configBGPOnVR()
                    self.configBGPOnSP()
                    if self.ospf_setup == 1:
                        self.configOSPFOnVR()
                        self.configOSPFOnSP()
                    self.createTunnels()
                    self.exchangeWaitTime()
                else:
                    self.step.genInfo('VR and SP initialization are skipped')

                self.verifyBGPStatus()
                self.verifyBGPAdvertise()

                if len(self.ospf_on_vr) >= 1:
                    self.verifyOSPFStatus()
                    self.verifyOSPFAdvertise()

                self.modifyBGPConfig()
                self.verifyBGPBehavior()

                self.modifyOSPFConfig()
                self.verifyOSPFBehavior()

    def regainVRsSession(self):
        self.step.genStep('Close and regain all VRs session.')
        clearAllVRInfo(self.vrs)
        self.vrs = createSpecificVRInfo(self.vr_names)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            if self.beyond_817 and self.vr_and_sp_reset == 1:
                self.step.genStep("Remove static routes from VRs")
                for key in self.bgp_on_vr:
                    vr_name = self.vr_names[int(key)]
                    vr_sess = self.vrs[int(key)]['vr_sess']
                    vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                    vr_gw = self.subnet_on_vr_gw[str(vr_name)]
                    configVRRoutes(vr_sess, vr_subnet, vr_gw, do_remove='remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            if self.beyond_817 and self.vr_and_sp_reset == 1:
                self.step.genStep("Remove user subnet from SPs")
                for key in self.bgp_on_sp:
                    sp = int(key)
                    sn = self.bgp_on_sp[str(key)]['subnet']
                    nh = self.subnet_on_sp_nh[int(key)]
                    for subnet in sn:
                        self.step.genStep("Remove user subnet [%s] from appliance %s" % (subnet, self.sp_names[sp]))
                        self.spsessions[sp].execute('no subnet %s' % subnet)
                        self.spsessions[sp].execute('no subnet %s nexthop %s' % (subnet, nh))
                self.step.genStep('Disable BGP/OSPF')
                for sess in self.spsessions:
                    sess.execute('bgp disable')
                    sess.execute('ospf disable')
                if len(self.tunnels) > 0:
                    self.step.genStep("Remove tunnels")
                    deleteTunnel(self.spsessions, wait_time=10)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory', timeout=60)
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)