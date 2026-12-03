from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import re, time

class SystemVxoaLinkIDRCTemp(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Enable Link IDRC
    2. Config Outbound Bandwidth
    3. Enable Subnet Sharing
    4. Create Tunnels between Hub appliance and Spoke appliances
    5. Verify connectivity between server TG and client TGs
    6. Config Opt Policies with priority 1 with all disable
    7. Send UDP traffic from from spoke TGs to Hub TG
    8. Send UDP traffic from wanem1/wanem2 to Hub TG
    9. Monitor and Verify Inbound Traffic on Hub appliance
    10. Monitor and Verify Inbound Traffic on Spoke appliances
    11. Send TCP and PING traffic
    12. Monitor and Verify Inbound Traffic on Hub appliance
    author: jhuang
    """
    
    # Overload the 'init' method to initialize variables
    def init(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        # variables
        self.sp_names = ['offshore6-vxa', 'offshore6-vxb', 'offshore6-vxd']
        self.sys_mode = ['router-inline', 'router-inline', 'router-inline']
        self.tg_names = ['offshore6-tga1', 'offshore6-tgb1', 'offshore6-tgd1']
        self.hub_sp = 2
        self.spoke_sp = [0, 1]
        self.spoke_involved = [0, 1]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.lan_ips = {
            'lan0': [self.tb_para['vxa-lan0-ip'], self.tb_para['vxb-lan0-ip'], self.tb_para['vxd-lan0-ip']],
            'lan1': [self.tb_para['vxa-lan1-ip'], self.tb_para['vxb-lan1-ip'], self.tb_para['vxd-lan1-ip']]
        }
        self.wan_ips = {
            'wan0': [self.tb_para['vxa-wan0-ip'], self.tb_para['vxb-wan0-ip'], self.tb_para['vxd-wan0-ip']],
            'wan1': [self.tb_para['vxa-wan1-ip'], self.tb_para['vxb-wan1-ip'], self.tb_para['vxd-wan1-ip']]
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2d_wan0', self.wan_ips['wan0'][0], self.wan_ips['wan0'][2], 0],
            ['a2d_wan1', self.wan_ips['wan1'][0], self.wan_ips['wan1'][2], 0],

            ['b2d_wan0', self.wan_ips['wan0'][1], self.wan_ips['wan0'][2], 1],
            ['b2d_wan1', self.wan_ips['wan1'][1], self.wan_ips['wan1'][2], 1],

            ['d2a_wan0', self.wan_ips['wan0'][2], self.wan_ips['wan0'][0], 2],
            ['d2b_wan0', self.wan_ips['wan0'][2], self.wan_ips['wan0'][1], 2],
            ['d2a_wan1', self.wan_ips['wan1'][2], self.wan_ips['wan1'][0], 2],
            ['d2b_wan1', self.wan_ips['wan1'][2], self.wan_ips['wan1'][1], 2]
        ]
        self.enable_idrc = True
        self.disable_boost = True
        self.monitor_if = 'wan0'
        self.outbound_kbps = [2000, 2000, 2000]
        self.expected_kbps = [1000, 1000, 2000]
        self.tg_reconnect = False
        self.wanem_traffic_enable = False
        self.wanem_index = 0
        self.enable_tcp_icmp_traffic = False
        self.router_names = {
            '0': {'wan0': 'rtr3', 'wan1': 'rtr4', 'lan1': 'rtr2', 'lan0': 'rtr1'},
            '1': {'wan0': 'rtr3', 'wan1': 'rtr4', 'lan1': 'rtr2', 'lan0': 'rtr1'},
            '2': {'wan0': 'rtr3', 'wan1': 'rtr4', 'lan1': 'rtr2', 'lan0': 'rtr1'}
        }
        self.sp_versions = [0, 0, 0]
        self.overlay_enable = False
        # Overlay bonding policy: High availability: 1, High quality: 2, High throughput: 3, High efficiency: 4
        self.overlay_bonding_policy = 1
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.sp_nepks = ["0.NE", "1.NE", "3.NE"]
        self.enable_qos_per_flow_maximum_rate_control = False
        self.qos_per_flow_maximum_rate_control = 1000
        self.user_defined_apps = [
            #[Priority, Application, Protocol, Source IP, Source Port, Dest IP, Dest Port, DSCP, Interface]
            [10, 'TestApp5001', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5001, 'any', 'any'],
            [11, 'TestApp5002', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5002, 'any', 'any'],
            [12, 'TestApp5003', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5003, 'any', 'any'],
            [13, 'TestApp5004', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5004, 'any', 'any'],
            [14, 'TestApp5005', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5005, 'any', 'any'],
            [15, 'TestApp5006', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5006, 'any', 'any'],
            [16, 'TestApp5007', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5007, 'any', 'any'],
            [17, 'TestApp5008', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5008, 'any', 'any'],
            [18, 'TestApp5009', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5009, 'any', 'any'],
            [19, 'TestApp5010', 'tcp/udp', '0.0.0.0/0', 0, '0.0.0.0/0', 5010, 'any', 'any']
        ]
        self.enable_route_maps = False
        self.pt_route_maps = [
            # [Priority, Match Cirteria, Destination, Appliance]
            [1, 'application:TestApp5002', 'pass-through shaped', 0],
            [1, 'application:TestApp5002', 'pass-through shaped', 1],
            [1, 'application:TestApp5002', 'pass-through shaped', 2]
        ]
        self.ports = {
            'tcp': 2153,
            'udp': [5001,5001]
        }
        # Overload the 'init' method to initialize variables
        self.init()
        # SPs
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # Flow Cli
        self.flowcli = FlowsCli()
        # Spoke SPs
        self.spoke_sp = self.__getSpokeAppliances()
        # Expected tunnel count
        self.tunnels_count = self.__calcTunnelsCount()
        # Wanem
        if self.wanem_traffic_enable:
            self.wanemsession = createWanemCliSession(self.wanem_index)
        # Router Names
        # self.router_names = self.__getILRMRouterNames()
        self.gmsrest = GmsRest()
        if self.overlay_enable:
            self.gmsrest.renameInterfaceLabels()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.lan_labels = self.gmsrest.getLANLabels()
            self.wan_labels = self.gmsrest.getWANLabels()
            self.step.genStep('Push labels')
            self.gmsrest.pushLabels()
            # for nepk in self.sp_nepks:
            #     postGmsRestSession(GmsRestURL.INTERFACELABELS_NEPK % nepk, {})

    def __getSpokeAppliances(self):
        spoke_sp = []
        for num in range(len(self.sp_names)):
            if num != self.hub_sp:
                spoke_sp.append(num)
        return spoke_sp

    def __calcTunnelsCount(self):
        tn_cnt = []
        for sp in range(len(self.sp_names)):
            tn_cnt.append(0)
            for tn in self.tunnels:
                if tn[-1] == sp:
                    tn_cnt[sp] += 1
        return tn_cnt

    def __configSubnetSharing(self, status='enable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_names[sp])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def __configTunnels(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, 15)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        self.step.genStep("Verify tunnels are created and up/active")
        for sp, name in enumerate(self.sp_names):
            self.verifyTunnelsUpCount([self.spsessions[sp]], self.tunnels_count[sp])
        # for num,sess in enumerate(self.spsessions):
        #     exp_count = self.tunnels_count[num]
        #     self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_names[num]))
        #     count = 0
        #     for j in range(30):
        #         response = sess.execute("show tunnel summary")
        #         count = response.count("Up - Active")
        #         self.step.genInfo("%s tunnels are created and up/active." % count)
        #         if count == exp_count:
        #             break
        #         time.sleep(10)
        #     assert_equal(count, exp_count)

    def __verifyConnectivity(self):
        self.step.genStep('Verify connectivity between all 3 tgs')
        if self.tg_reconnect:
            clearAllTgInfos(self.tgs)
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        for num in self.spoke_sp:
            self.step.genInfo("Ping from %s to %s" % (self.tg_names[num], self.tg_names[self.hub_sp]))
            self.tgs[num]['tgsess'].execute('nohup ping %s &' % self.tgs[self.hub_sp]["datapath_ip"])

        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)

        self.step.genInfo('Verify should be 2 ping flows on the hub appliance')
        ret1 = self.flowcli.verifyFlowsCount(spsession = self.spsessions[self.hub_sp],
                                            expected = 1,
                                            ports = ['0'],
                                            src_ip = self.tgs[self.spoke_sp[0]]['datapath_ip'],
                                            dst_ip = self.tgs[self.hub_sp]["datapath_ip"]
                                            )
        assert_true(ret1)

        ret2 = self.flowcli.verifyFlowsCount(spsession = self.spsessions[self.hub_sp],
                                            expected = 1,
                                            ports = ['0'],
                                            src_ip = self.tgs[self.spoke_sp[1]]['datapath_ip'],
                                            dst_ip = self.tgs[self.hub_sp]["datapath_ip"]
                                            )
        assert_true(ret2)

    def __getILRMRouterNames(self):
        for sp, name in enumerate(self.sp_names):
            if self.sys_mode[sp] == 'router-inline' or self.sys_mode[sp] == 'router':
                self.step.genInfo('Get Router Name for appliance %s' % name)
                response = self.spsessions[sp].execute('show running-config')
                rtr_config = response.split('\r\n')
                rtrs = {}
                for row in rtr_config:
                    data = row.strip()
                    if data.startswith('system router') and 'create interface' in data:
                        self.step.genInfo("Matched row: %s" % data)
                        tmp = data.split()
                        rtrs[str(tmp[-2])] = tmp[2]
                self.step.genInfo("Router Name: %s" % rtrs)
                self.router_names[str(sp)] = rtrs
        self.step.genInfo("router_names: %s" % self.router_names)
        return self.router_names

    def __createOverlay(self):
        self.step.genStep('Remove applied Overlay')
        self.gmsrest.removeApplyOverlay()
        self.step.genStep('Remove Overlay')
        self.gmsrest.delOverlays()
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies from appliance %s.' % self.sp_names[num])
            deleteRoutePolicies(sess)
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep('Config interface labels on all appliances')
        self.step.genStep("Get lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('Config interface labels on %s' % self.sp_names[sp])
            if self.sys_mode[sp] == 'router-inline' or self.sys_mode[sp] == 'router':
                self.step.genStep('Set lan0 label to be: Voice')
                lan0_rtr = self.router_names[str(sp)]['lan0']
                lan0_ip = self.lan_ips['lan0'][sp]
                lan0_label = int(self.lan_labels['Voice'])
                sess.execute('system router %s ip %s label %s' % (lan0_rtr, lan0_ip, lan0_label))
                self.step.genStep('Set wan0 label to be: MPLS')
                wan0_rtr = self.router_names[str(sp)]['wan0']
                wan0_ip = self.wan_ips['wan0'][sp]
                wan0_label = int(self.wan_labels['MPLS'])
                sess.execute('system router %s ip %s label %s' % (wan0_rtr, wan0_ip, wan0_label))
                self.step.genStep('Set lan1 label to be: Data')
                lan1_rtr = self.router_names[str(sp)]['lan1']
                lan1_ip = self.lan_ips['lan1'][sp]
                lan1_label = int(self.lan_labels['Data'])
                sess.execute('system router %s ip %s label %s' % (lan1_rtr, lan1_ip, lan1_label))
                self.step.genStep('Set wan1 label to be: Internet')
                wan1_rtr = self.router_names[str(sp)]['wan1']
                wan1_ip = self.wan_ips['wan1'][sp]
                wan1_label = int(self.wan_labels['Internet'])
                sess.execute('system router %s ip %s label %s' % (wan1_rtr, wan1_ip, wan1_label))
            elif self.sys_mode[sp] == 'bridge':
                sess.execute("interface lan0 label %s" % int(self.lan_labels['Voice']))
                sess.execute("interface wan0 label %s" % int(self.wan_labels['MPLS']))
                sess.execute("interface lan1 label %s" % int(self.lan_labels['Data']))
                sess.execute("interface wan1 label %s" % int(self.wan_labels['Internet']))
        time.sleep(15)

        self.step.genStep("Setup Overlay Primary to be: %s" % self.monitor_if)
        lan_label = self.lan_labels['Data'] if self.monitor_if == 'wan1' else self.lan_labels['Voice']
        wan_label = self.wan_labels['Internet'] if self.monitor_if == 'wan1' else self.wan_labels['MPLS']
        backup_label = self.wan_labels['MPLS'] if self.monitor_if == 'wan1' else self.wan_labels['Internet']
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {
            "name": ol,
            "topology": {
                "topologyType": 2,
                "hubs": [self.sp_nepks[self.hub_sp]]
            },
            "match": {
                "interfaceLabel": lan_label
            },
            "useBackupOnBrownout": False,
            "crossConnect": self.overlay_cross_connect,
            "bondingPolicy": self.overlay_bonding_policy,
            "trafficClass": self.overlay_traffic_class,
            "wanPorts": {
                "primary": [wan_label],
                "backup": [backup_label]
            }
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        #self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        overlay_data = {}
        overlay_data[str(self.ol_id)] = self.sp_nepks
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, overlay_data)

        self.step.genStep('Sleep 90 seconds')
        time.sleep(90)

        self.step.genStep('Check and verify underlay and overlay tunnels are created and up/active.')
        for sp, sess in enumerate(self.spsessions):
            tn_cnt = 0
            for i in range(1, 20):
                result = sess.execute("show tunnel summary")
                assert_true('bondedTunnel_' in result and 'tunnel_' in result)
                tn_cnt = result.count("Up - Active")
                dn_cnt = result.count("Down")
                if tn_cnt > 0 and dn_cnt == 0:
                    break
                else:
                    self.step.genStep('Sleep 10 seconds and check tunnel again')
                    time.sleep(10)
            assert_true(tn_cnt >= 4)

    def __configLinkIDRC(self, state='enable'):
        self.step.genStep('%s Link DRC' % str(state).capitalize())
        for sp, sess in enumerate(self.spsessions):
            if self.sp_versions[sp] != 0:
                sp_version = self.sp_versions[sp]
            else:
                sp_version = getApplianceVersion(sess, 'first_3d_int')
                self.sp_versions[sp] = sp_version
            if sp_version <= 814 and sp_version != 0:
                sess.execute("system bandwidth rx-target %s" % state)
            else:
                sess.execute("system bandwidth if-rx-target %s" % state)
            time.sleep(5)

    def __configPerFlowMaximumRateControl(self, state='enable', max_rc=1000):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('%s Per-Flow Maximum Rate Control on %s' % (str(state).capitalize(), self.sp_names[sp]))
            max_rc = 0 if state == 'disable' else max_rc
            for tc in range(1,11):
                sess.execute("shaper outbound wan traffic-class %s flow-rate-limit %s" % (tc, max_rc))
            sess.execute("shaper inbound wan %s" % state)
            if state == 'enable':
                sess.execute("shaper inbound wan max-bandwidth %s" % self.outbound_kbps[sp])
                for tc in range(1, 11):
                    sess.execute("shaper inbound wan traffic-class %s flow-rate-limit %s" % (tc, max_rc))
            time.sleep(5)

    def __configUserDefinedApplications(self, state='enable'):
        self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
        self.step.genInfo("self.beyond818: %s" % self.beyond818)
        if self.beyond818:
            self.step.genInfo("We can NOT create user defined application on appliance since VXOA 8.1.8+")
            self.step.genInfo("Please configure application using orchestrator")
            self.__configUDAByOrchestratorRESTAPI(state)
        else:
            uda_cnt = len(self.user_defined_apps)
            if state=='enable':
                self.step.genStep('Create %s different user defined applications' % uda_cnt)
            for sp, sess in enumerate(self.spsessions):
                if state=='enable':
                    self.step.genStep('Create %s different user defined applications on %s' % (uda_cnt, self.sp_names[sp]))
                else:
                    self.step.genStep('Remove %s user defined applications from %s' % (uda_cnt, self.sp_names[sp]))
                for num, uda in enumerate(self.user_defined_apps):
                    cmd  = "application %s" % uda[0]
                    if state == 'enable':
                        cmd += " %s" % uda[1]
                        cmd += " protocol %s" % uda[2]
                        cmd += " src-ip %s" % 'any-ipv4' if uda[3]=='0.0.0.0/0' else uda[3]
                        cmd += " src-port %s" % 'any' if uda[4]==0 else uda[4]
                        cmd += " dst-ip %s" % 'any-ipv4' if uda[5]=='0.0.0.0/0' else uda[5]
                        cmd += " dst-port %s" % uda[6]
                        cmd += " dscp %s" % uda[7]
                        cmd += " vlan %s" % uda[8]
                    else:
                        cmd = "no %s" % cmd
                    sess.execute(cmd)
                time.sleep(5)

    def __configUDAByOrchestratorRESTAPI(self, state='enable'):
        uda_act = 'Remove' if state == 'disable' else 'Create'
        uda_cnt = len(self.user_defined_apps)
        self.step.genStep('%s %s different user defined applications by Orchestrator REST APIs' % (uda_act, uda_cnt))
        for num, uda in enumerate(self.user_defined_apps):
            if state == 'enable':
                uda_data = {
                    "appType": 6,
                    "id": uda[0],
                    "name": "%s" % uda[1],
                    "description": "",
                    "confidence": 100,
                    "disabled": False,
                    "protocol": "%s" % uda[2],
                    "either_port": "",
                    "src_port": "%s" % uda[6],
                    "dst_port": "%s" % uda[6],
                    "either_ip": "",
                    "src_ip": "",
                    "dst_ip": "",
                    "either_dns": "",
                    "src_dns": "",
                    "dst_dns": "",
                    "either_geo": "",
                    "src_geo": "",
                    "dst_geo": "",
                    "either_service": "",
                    "src_service": "",
                    "dst_service": "",
                    "vlan": "",
                    "dscp": ""
                }
                postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % uda[0], uda_data)
            else:
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % uda[0])
            time.sleep(2)
        self.step.genStep("Sleep 60 seconds to sync uda to appliances")
        time.sleep(60)

    def __configOutboundBandwidth(self, outbound_bw):
        for sp, bw in enumerate(outbound_bw):
            self.step.genStep("Set %s outbound bandwidth to be %s Kbps on %s" % (self.monitor_if,bw,self.sp_names[sp]))
            if self.sys_mode[sp] == 'router-inline' or self.sys_mode[sp] == 'router':
                cmd_1 = "system router %s" % self.router_names[str(sp)][self.monitor_if]
                cmd_2 = " ip %s " % self.wan_ips[self.monitor_if][sp]
                cmd_3 = " outbound-max-bw %s" % bw
                self.spsessions[sp].execute(cmd_1 + cmd_2 + cmd_3)
            elif self.sys_mode[sp] == 'bridge':
                self.spsessions[sp].execute("system mode bridge bvi0 outbound-max-bw %s" % bw)
                self.spsessions[sp].execute("system mode bridge bvi1 outbound-max-bw %s" % bw)

    def __configOptPolicies(self, priority=1):
        self.step.genStep("Disable boost (No optimization).")
        opt_disable = "protocol-specific none network-memory balanced payload disable header disable tcp disable"
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Add new Optimization Policies on appliance %s" % self.sp_names[sp])
            sess.execute('opt-map map1 %s comment ""' % priority)
            sess.execute('opt-map map1 %s match matchstr any' % priority)
            sess.execute('opt-map map1 %s set %s' % (priority, opt_disable))
            time.sleep(5)

    def __configRoutePolicies(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_names[num])
            deleteRoutePolicies(sess)
            self.step.genStep('Add new Route Policies on %s.' % self.sp_names[num])
            for rp in self.pt_route_maps:
                if rp[-1] == num:
                    sess.execute('route-map map1 %s comment ""' % rp[0])
                    sess.execute('route-map map1 %s match matchstr %s' % (rp[0], rp[1]))
                    sess.execute('route-map map1 %s set %s' % (rp[0], rp[2]))
            time.sleep(5)
            sess.execute('show route-map map1')

    def adjustExpectedResults(self):
        pass

    def systemVxoaLinkIDRCTemp(self):
        if self.enable_idrc:
            self.__configLinkIDRC('enable')

        self.__configOutboundBandwidth(self.outbound_kbps)

        if self.enable_qos_per_flow_maximum_rate_control:
            self.__configPerFlowMaximumRateControl('enable', self.qos_per_flow_maximum_rate_control)
            self.__configUserDefinedApplications('enable')

        self.__configSubnetSharing('enable')

        if self.enable_route_maps:
            self.__configRoutePolicies()

        if self.disable_boost:
            self.__configOptPolicies(1)

        if self.overlay_enable:
            self.__createOverlay()
        else:
            self.__configTunnels()

        self.__abortTraffic(1, 15)
        self.__verifyConnectivity()
        self.__abortTraffic(1, 15)

        if self.enable_qos_per_flow_maximum_rate_control:
            self.spoke_sp  = self.spoke_involved

        self.adjustExpectedResults()

        self.__sendTraffic('udp')
        self.__verifyInboundTrafficNotSurpass(self.hub_sp, self.monitor_if, self.expected_kbps[self.hub_sp])

        if self.wanem_traffic_enable:
            self.__sendTrafficFromWanemToHubTG()

        for num in self.spoke_sp:
            self.__verifyInboundTrafficNotSurpass(num, self.monitor_if, self.expected_kbps[num])

        if self.enable_tcp_icmp_traffic:
            self.__sendTraffic('tcp')
            self.__sendTraffic('icmp')
            self.__verifyInboundTrafficNotSurpass(self.hub_sp, self.monitor_if, self.expected_kbps[self.hub_sp])

    def __sendTrafficFromWanemToHubTG(self, type='udp', bw='2M'):
        self.step.genStep("Send %s type traffic from wanem %s to the hub tg" % (type, self.wanem_index))
        if type == 'udp':
            dst_ip = self.tgs[self.hub_sp]["datapath_ip"]
            self.tgs[self.hub_sp]['tgsess'].execute('nohup iperf -s -B %s -u &' % dst_ip)
            self.wanemsession.execute('nohup iperf -i 1 -c %s -t 2000 -u -b %s &' % (dst_ip, bw))
        time.sleep(10)

    def __sendTraffic(self, type):
        self.step.genStep("Send %s type traffic from spoke/client tg to the hub/server tg" % type)
        # We can NOT use the common func to send flows from two client TGs to one server TG at the same time
        dst_ip = self.tgs[self.hub_sp]["datapath_ip"]
        if self.tg_reconnect:
            clearAllTgInfos(self.tgs)
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        if type == 'udp':
            cmd_s = 'nohup iperf -s -B %s -u &' % dst_ip
            self.step.genInfo("udp server: %s" % cmd_s)
            self.tgs[self.hub_sp]['tgsess'].execute(cmd_s)
            for num in self.spoke_sp:
                src_ip = self.tgs[num]["datapath_ip"]
                udp_port = self.ports['udp'][num]
                cmd = 'nohup iperf -i 1 -B %s -c %s -t 2000 -u -p %s -b 100M &' % (src_ip, dst_ip, udp_port)
                self.step.genInfo("udp client %s: %s" % (num, cmd))
                self.tgs[num]['tgsess'].execute(cmd)
        elif type == 'tcp':
            cmd_s = 'nohup tcpperf -s %s &' % self.ports['tcp']
            self.step.genInfo("tcp server: %s" % cmd_s)
            self.tgs[self.hub_sp]['tgsess'].execute(cmd_s)
            for num in self.spoke_sp:
                tcp_port = self.ports['tcp']
                cmd = 'nohup tcpperf -c %s %s -d 3600 -r 5000000 -e 10000000000000 -i 1 &' % (dst_ip, tcp_port)
                self.step.genInfo("tcp client %s: %s" % (num, cmd))
                self.tgs[num]['tgsess'].execute(cmd)
        elif type == 'icmp':
            for num in self.spoke_sp:
                cmd = 'nohup ping %s &' % dst_ip
                self.step.genInfo("ping: %s" % cmd)
                self.tgs[num]['tgsess'].execute(cmd)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def __abortTraffic(self, is_wait=1, wait_time=15):
        self.step.genStep("Abort traffic")
        for num, tg in enumerate(self.tgs):
            self.step.genInfo("Kill all ping/tcpperf/iperf on tg: %s" % self.tg_names[num])
            tg['tgsess'].execute('killall -9 ping')
            tg['tgsess'].execute('killall -9 iperf')
            tg['tgsess'].execute('killall -9 tcpperf')
        if self.wanem_traffic_enable:
            self.step.genInfo("Kill iperf on wanem: %s" % self.wanem_index)
            self.wanemsession.execute('killall -9 iperf')
        if is_wait==1:
            self.step.genInfo("Sleep %s seconds" % wait_time)
            time.sleep(wait_time)

    def __verifyInboundTrafficNotSurpass(self, sp=0, interface='wan0', bw=2000):
        hub_spoke = 'hub' if sp == self.hub_sp else 'spoke'
        sp_str = '%s appliance %s %s interface' % (hub_spoke, self.sp_names[sp], interface)
        self.step.genStep("Verify inbound bandwidth on %s does not surpass %s Kpbs." % (sp_str, bw))
        """
        :param sp: 0, 1, 2
        :param interface: wan0, lan0, wan1, lan1, mgmt0, mgmt1
        :param bw: 1000, 2000
        To verify the expected flow rate like these:
            should close to 340 Kbps
            should close to 650 Kbps
            should use at least 1 Mbps
            should not surpass 1 Mbps
            should close to 1.3 Mbps
            should close 700 Kbps
            should not surpass 2 Mbps
        We should check the average bw have a 15 percentage average deviation:
            expected_bw * 0.85 <= average_bw <= expected_bw * 1.15            
        """
        self.step.genStep("Monitor interface %s on appliance %s" % (interface, self.sp_names[sp]))
        not_surpass = False
        self.spsessions[sp].execute("")
        self.spsessions[sp].execute("monitor %s" % interface)
        self.step.genInfo("Sleep 10 seconds")
        time.sleep(10)
        self.spsessions[sp].sendcontrol('c')
        monitor_output = self.spsessions[sp].execute("")
        monitor_lines = re.findall(r'([ 0-9]+)', monitor_output)
        assert_true(len(monitor_lines) >= 1)
        avg_rx = []
        avg_tx = []
        for num, row in enumerate(monitor_lines):
            data = row.split()
            if len(data) == 8:
                avg_rx.append(int(data[2]))
                avg_tx.append(int(data[3]))
        if sp == self.hub_sp:
            self.step.genInfo("%s Rx: %s" % (interface, avg_rx))
            avg_bw = int(sum(avg_rx)/len(avg_rx))
        else:
            self.step.genInfo("%s Tx: %s" % (interface, avg_tx))
            avg_bw = int(sum(avg_tx)/len(avg_tx))

        self.step.genInfo("expected_bw: %s ~ %s" % (bw * 0.85, bw * 1.15))
        self.step.genInfo("avg_bw: %s" % avg_bw)
        if (avg_bw > bw * 0.85) and (avg_bw <= bw * 1.15):
            not_surpass = True
        self.step.genStep("Inbound traffic avg_bw: %s, expected_bw: %s, not_surpass: %s" % (avg_bw, bw, not_surpass))
        assert_true(not_surpass)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.__abortTraffic(0)

            if self.wanem_traffic_enable:
                self.step.genStep("Close Wanem")
                closeWanemCliSession(self.wanemsession)

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            if self.disable_boost:
                self.step.genStep('Remove opt policies 1')
                for sess in self.spsessions:
                    sess.execute('no opt-map map1 1')

            if self.enable_route_maps:
                self.step.genStep('Remove route policies 1')
                for sess in self.spsessions:
                    sess.execute('no route-map map1 1')

            if self.enable_idrc:
                self.__configLinkIDRC('disable')

            if self.enable_qos_per_flow_maximum_rate_control:
                self.__configPerFlowMaximumRateControl('disable')
                self.__configUserDefinedApplications('disable')

            self.step.genStep("Reset outbound bandwidth")
            self.__configOutboundBandwidth([2000,2000,2000])

            self.step.genStep('Remove applied overlay.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Sleep 30 seconds.')
            time.sleep(30)
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions)

            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)