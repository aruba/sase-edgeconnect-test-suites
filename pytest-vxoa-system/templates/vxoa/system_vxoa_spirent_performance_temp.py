import lab_credentials
from api.cli.flowscli import FlowsCli
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.spirent_helpers import *
from api.common.vrcli import *
from StcPython import StcPython
import pdb
import os
import sys
import random

class SystemVxoaSpirentPerformanceTemp(FlowsHelpers, unittest.TestCase):
    """
    author: shchen
    """

    # Overload the 'init' method to initialize or change variable

    def init(self):
        self.sp_names = ['nss-ecus', 'nss-ecxl', 'nss-ecxl-p']
        self.routerId = (lab_credentials.get('ip_0789'))
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = 27

    def setUp(self):
        self.skip_errors = True
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # appliances eclb is hub, ecxl,ecxlp are spokes.
        self.init()
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.spsession_shell1 = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell1)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs_info = createSpecificTgInfos(["nssecxl-tg1", "nssecxlp-tg1"], params_match_rule='full')
        self.tgs = [self.tgs_info[0], self.tgs_info[1]]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[2], status="enable", side='both')
        self.spsessions[0].execute("system auto-subnet bgp-redistribute enable")
        self.spsessions[0].execute("system auto-subnet ospf-redistribute enable")
        self.spsessions[1].execute("system auto-subnet bgp-redistribute enable")
        self.spsessions[1].execute("system auto-subnet ospf-redistribute enable")
        self.spsessions[2].execute("system auto-subnet bgp-redistribute enable")
        self.spsessions[2].execute("system auto-subnet ospf-redistribute enable")
        # Spirent python STC
        self.stc = StcPython()
        self.ol_name = "test_ol"
        self.ol_name1 = "test_ol1"
        self.tunnel_overlay1 = "to_%s_%s" % (self.sps[1]['name'].upper(), self.ol_name1)
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.ol_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        self.beyond_87 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.7')
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))
        self.beyond8210 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        # self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.testbed = GmsTestGlobals().getTestbed()
        self.wins = self.testbed.components(role='wincli')
        self.win_sessions = [WinSession(x) for x in self.wins]
        self.win_sessions[0].execute('cd Project_0010')
        self.win_sessions[0].execute('pwd')
        self.boost = True if os.getenv("BOOSTTRAFFIC") == 'TRUE' else False

    def settingLogLevel(self):
        self.step.genStep("Setting Log Level to Notice.")
        data = {
            "threshold_size": 52428800,
            "keep_number": 30,
            "min_priority": "Notice",
            "auditlog": "local0",
            "flow": "local2",
            "system": "local1"
        }
        ret = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[0])
        ret1 = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[1])
        ret2 = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[2])
        self.step.genStep("Wait for 10s.")
        time.sleep(10)

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_lan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            wan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            lan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))

            response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 10000000")
            sess.execute("shaper inbound wan max-bandwidth 10000000")

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.acl_name = "anyacl"
        self.acl1 = "defacl"
        self.ol_name = "test_ol"
        self.ol_name1 = "test_ol1"
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0]['id']
        if self.beyond_87:
            # Set hub
            self.step.genStep("Restore all appliances to Role Mesh.")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 0})
            self.step.genStep("Set appliance %s to Role Hub." % self.sp_id)
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 1})
        self.bonding_policy = 1
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (self.ol_name, bonding_policy_map[str(self.bonding_policy)]))

        overlay_data = {"name": self.ol_name,
                        "topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": self.bonding_policy,
                        "boostTraffic": self.boost,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                               "backup": []}}
                        }

        overlay_data1 = {"name": self.ol_name1,
                         "topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                         "match": {"acl": self.acl1},
                         "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                         "bondingPolicy": self.bonding_policy,
                         "boostTraffic": self.boost,
                         "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                         "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                      "backup": []},
                         "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                         "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                            "localBreakout": {
                                                "primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                "backup": []
                                            }}
                         }

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        self.ol_id1 = self.gmsrest.addOverlay(overlay_data1)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sp_names]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id1)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(25)
        # self.step.genStep("Verify 2 tunnels are applied by overlay on ecxl.")
        # self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)
        # self.step.genStep("Verify 6 tunnels are applied by overlay on sp.")
        # self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=6)

    def configAcl(self):
        self.step.genStep("Configure 300 ACLs on appliances.")
        self.acl1 = "defacl"
        self.acl_name = "anyacl"
        self.acl_name1 = "anyacl1"
        self.acl_name2 = "anyacl2"
        cmd = ["no access-list %s" % self.acl_name,
               "no access-list %s" % self.acl_name1,
               "no access-list %s" % self.acl_name2,
               "no access-list %s" % self.acl1,
               "access-list %s 10 permit matchstr any" % self.acl1]
        list(map(lambda x: self.spsessions[0].execute(x), cmd))
        list(map(lambda x: self.spsessions[1].execute(x), cmd))
        list(map(lambda x: self.spsessions[2].execute(x), cmd))
        for i in range(1, 101):
            self.spsessions[0].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name, i, i))
            self.spsessions[1].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name, i, i))
            self.spsessions[2].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name, i, i))
            self.spsessions[0].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name1, i, i))
            self.spsessions[1].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name1, i, i))
            self.spsessions[2].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name1, i, i))
            self.spsessions[0].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name2, i, i))
            self.spsessions[1].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name2, i, i))
            self.spsessions[2].execute("access-list %s %d permit matchstr either_ip:%d.1.1.1/32" % (self.acl_name2, i, i))
        time.sleep(30)

    def configCompound(self):
        self.deleteAppDefinition()
        self.step.genStep("Add 16 new application definition with type Compound.")
        self.either_ip = []
        self.app_id = list(range(1, 16))
        self.eIp = list(range(1, 21))
        for ip in self.eIp:
            subIp = "%d.1.1.1/32" % ip
            self.either_ip.append(subIp)
        time.sleep(5)
        for id in self.app_id:
            compoundConfig = {
                "id": "%d" % id,
                "name": "app%d" % id,
                "description": "",
                "confidence": 100,
                "disabled": False,
                "protocol": "",
                "either_port": "",
                "src_port": "",
                "dst_port": "",
                "either_ip": ','.join(self.either_ip),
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
            postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % '%d' % id, compoundConfig)
        compoundConfig1 = {
            "id": "%d" % 16,
            "name": "app16",
            "description": "",
            "confidence": 100,
            "disabled": False,
            "protocol": "",
            "either_port": "",
            "src_port": "",
            "dst_port": "53",
            "either_ip": "",
            "src_ip": (lab_credentials.get('ip_0779') + "/24"),
            "dst_ip": (lab_credentials.get('ip_0776') + "/32"),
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
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % 16, compoundConfig1)
        time.sleep(20)

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        app_id = 17
        for i in range(16):
            app_id = app_id - 1
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % '%d' % app_id)
        time.sleep(10)

    def addSubnet(self):
        self.step.genStep(("Add 0.0.0.0/0 on SP1."))
        spa_cmd = [("no subnet 0.0.0.0/0"),
                   ("subnet 0.0.0.0/0"),
                   ("subnet 0.0.0.0/0 advertize enable")
                   ]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genStep("Wait for 10s.")
        time.sleep(10)

    def configBgpPeer(self):
        self.step.genStep("Config Bgp peer on appliance %s" % self.sp_names[0])
        self.spsessions[0].execute("no bgp router-id %s" % self.routerId)
        self.spsessions[0].execute("no bgp asn 100")
        self.spsessions[0].execute(("no bgp neighbor " + lab_credentials.get('ip_0792')))
        self.spsessions[0].execute("bgp router-id %s" % self.routerId)
        self.spsessions[0].execute("bgp asn 100")
        self.spsessions[0].execute("bgp enable")
        self.spsessions[0].execute(("no bgp neighbor " + lab_credentials.get('ip_0792') + " next-hop-self enable"))
        if self.beyond8210:
            self.spsessions[0].execute(("bgp neighbor " + lab_credentials.get('ip_0792') + " remote-as 100"))
            self.spsessions[0].execute(("bgp neighbor " + lab_credentials.get('ip_0792') + " route-map default_rtmap_bgp_inbound_br inbound"))
            self.spsessions[0].execute(("bgp neighbor " + lab_credentials.get('ip_0792') + " route-map default_rtmap_bgp_outbound_br outbound"))
        else:
            self.spsessions[0].execute(("bgp neighbor " + lab_credentials.get('ip_0792') + " remote-as 100 branch"))
        time.sleep(20)

    def injectBgpRoute(self):
        self.step.genStep("Config Spirent BGP to advertise %s routes" % self.spirent_adv_expected)
        self.step.genStep(("BGP Source: " + lab_credentials.get('ip_0792')))
        self.spirentInit(self.stc)
        self.step.genStep("Sleep 60 seconds for BGP session to be Established.")
        time.sleep(60)
        self.step.genStep("Verify BGP Peer state should be Established.")
        is_up = False
        output = self.spsessions[0].execute("show bgp neighbors")
        lines = output.splitlines()
        for line in lines:
            if self.peer_ip in line and "Established" in line:
                is_up = True
                break
            time.sleep(5)
        return is_up

    def verifyBGPLearnedFromSpirent(self, exp_cnt=''):
        self.step.genStep("verifyBGPLearnedFromSpirent, exp_cnt: %s" % exp_cnt)
        output = self.spsession_shell.execute('sc show subnet dump |grep "Route Table"')
        totalRcvd = re.findall(r'Route Table: (.*[\d])', output)[0]
        bgpRcvd = re.findall(r'(^\d+)', totalRcvd)[0]
        assert (int(exp_cnt) < int(bgpRcvd))

    def sendTraffic(self):
        self.stopTraffic()
        self.step.genStep("Sending traffic from tga to tgb")
        self.tgs[0]['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_0804') + " &"))
        # self.tgs[1]['tgsess'].execute('nohup iperf -s -i 1 -B <redacted-ip> -u &')
        # time.sleep(5)
        # self.tgs[0]['tgsess'].execute('nohup iperf -i 1 -B <redacted-ip> -c <redacted-ip> -t 100000 -b 50M -u &')

    def stopTraffic(self):
        self.step.genStep("Stop sending traffic from tga to tgb")
        self.tgs[0]['tgsess'].execute('killall -9 ping')
        time.sleep(5)
        self.tgs[1]['tgsess'].execute('killall -9 ping')

    def createTraffic(self):
        self.step.genStep("Start create traffic.")
        output = self.win_sessions[0].execute('tclsh.exe ./test.tcl', timeout=2)
        self.step.genInfo(output)

    def verifyFlows(self):
        spaTunnelList = [self.tunnel_overlay1, self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]
        source_ip = ["10.7.139.%d" % random.randint(80, 95)]
        des_ip = [(lab_credentials.get('ip_0776'))]
        self.step.genStep("Verify flow go through tunnel.")
        self.flows = self.fCli.getFlows(self.spsessions[0])
        for flow in self.flows['Flows']:
            if flow["ip1"] in source_ip and flow["ip2"] in des_ip:
                assert_true(flow["tunnel"] in spaTunnelList)

    def monitorCpu(self):
        pass

    def spirentInit(self, stc):
        pass

    def systemVxoaSpirentPerformanceTemp(self):
        pass

    def exportToXLSGraph(self):
        import xlsxwriter
        vxoa_version = getApplianceVersion(self.spsessions[0], 'full')
        workbook = xlsxwriter.Workbook('%sBGP_flow_cpu_rate_%s_%s.xlsx' % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version))
        worksheet = workbook.add_worksheet()
        bold = workbook.add_format({'bold': 1})

        # Add the worksheet data that the charts will refer to.
        headings = ['Seconds', 'Flow Creation Num', 'CPU Idle']

        flow_value = []
        for data in self.data_graph:
            flow_value.append(data)

        cpu_idle = []
        for data in self.data_graph1:
            cpu_idle.append(data)

        ping_delay = []
        for data in self.data_graph2:
            ping_delay.append(data)

        index_seconds = []
        for i in range(len(flow_value)):
            index_seconds.append(i)

        data = [
            index_seconds,
            flow_value,
            cpu_idle,
            ping_delay
        ]

        worksheet.write_row('A1', headings, bold)
        worksheet.write_column('A2', data[0])
        worksheet.write_column('B2', data[1])
        worksheet.write_column('C2', data[2])
        worksheet.write_column('D2', data[3])

        # Create a new chart object. In this case a combined chart.
        chart1 = workbook.add_chart({'type': 'line'})
        chart2 = workbook.add_chart({'type': 'line'})
        # chart3 = workbook.add_chart({'type': 'line'})
        # chart4 = workbook.add_chart({'type': 'line'})
        chart1.height = 500
        chart1.width = 6000
        # chart3.height = 500
        # chart3.width = 6000
        # Configure the first series.
        chart1.add_series({
            'name': '=Sheet1!$B$1',
            'categories': '=Sheet1!$A$2:$A$%d' % (len(index_seconds) + 1),
            'values': '=Sheet1!$B$2:$B$%d' % (len(index_seconds) + 1),
        })
        chart2.add_series({
            'name': '=Sheet1!$C$1',
            'categories': '=Sheet1!$A$2:$A$%d' % (len(index_seconds) + 1),
            'values': '=Sheet1!$C$2:$C$%d' % (len(index_seconds) + 1),
            'line': {'color': 'red'},
            'y2_axis': True,
        })
        # chart3.add_series({
        #     'name': '=Sheet1!$B$1',
        #     'categories': '=Sheet1!$A$2:$A$%d' % (len(index_seconds) + 1),
        #     'values': '=Sheet1!$B$2:$B$%d' % (len(index_seconds) + 1),
        # })
        # chart4.add_series({
        #     'name': '=Sheet1!$D$1',
        #     'categories': '=Sheet1!$A$2:$A$%d' % (len(index_seconds) + 1),
        #     'values': '=Sheet1!$D$2:$D$%d' % (len(index_seconds) + 1),
        #     'line': {'color': 'yellow'},
        #     'y2_axis': True,
        # })
        # Combine the charts.
        chart1.combine(chart2)
        # chart3.combine(chart4)
        # Add a chart title and some axis labels.
        chart1.set_title({'name': '%sBGP Flow Cpu Rate -%s - %s' % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version)})
        chart1.set_x_axis({'name': 'Seconds'})
        chart1.set_y_axis({'name': 'Flow Num'})
        chart2.set_y2_axis({'name': 'Cpu Num'})
        # chart3.set_title({'name': '%sBGP Flow Delay Rate -%s - %s' % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version)})
        # chart3.set_x_axis({'name': 'Seconds'})
        # chart3.set_y_axis({'name': 'Flow Num'})
        # chart4.set_y2_axis({'name': 'Delay Num'})
        # Set an Excel chart style. Colors with white outline and shadow.
        chart1.set_style(10)
        # chart3.set_style(10)
        # Insert the chart into the worksheet (with an offset).
        worksheet.insert_chart('E2', chart1, {'x_offset': 50, 'y_offset': 20})
        # worksheet.insert_chart('E32', chart3, {'x_offset': 50, 'y_offset': 20})
        workbook.close()

    def make_patch_spines_invisible(self, ax):
        ax.set_frame_on(True)
        ax.patch.set_visible(False)
        for sp in list(ax.spines.values()):
            sp.set_visible(False)

    def exportMatplot(self):
        import matplotlib
        matplotlib.use('Agg')
        from matplotlib.pyplot import MultipleLocator
        import matplotlib.pyplot as plt
        vxoa_version = getApplianceVersion(self.spsessions[0], 'full')
        plt.rcParams['figure.autolayout'] = True
        fig, host = plt.subplots(1, 1, figsize=(51, 15))
        fig.subplots_adjust(right=0.55)
        par1 = host.twinx()
        par2 = host.twinx()
        # Offset the right spine of par2.  The ticks and label have already been
        # placed on the right by twinx above.
        par2.spines["right"].set_position(("axes", 1.1))
        # Having been created by twinx, par2 has its frame off, so the line of its
        # detached spine is invisible.  First, activate the frame but make the patch
        # and spines invisible.
        self.make_patch_spines_invisible(par2)
        # Second, show the right spine.
        par2.spines["right"].set_visible(True)

        flow_value = []
        for data in self.data_graph:
            flow_value.append(data)

        cpu_idle = []
        for data in self.data_graph1:
            cpu_idle.append(data)

        ping_delay = []
        for data in self.data_graph2:
            ping_delay.append(data)

        if len(flow_value) < len(cpu_idle):
            len1 = len(cpu_idle) - len(flow_value)
            for i in range(len1):
                cpu_idle.pop()

        if len(ping_delay) < len(cpu_idle):
            len2 = len(cpu_idle) - len(ping_delay)
            for i in range(len2):
                ping_delay.append(ping_delay[-1])

        if len(ping_delay) > len(cpu_idle):
            len3 = len(ping_delay) - len(cpu_idle)
            for i in range(len3):
                ping_delay.pop()

        index_seconds = []
        for i in range(len(flow_value)):
            index_seconds.append(i)

        data = [
            index_seconds,
            flow_value,
            cpu_idle,
            ping_delay
        ]

        p1, = host.plot(data[0], data[1], "b-", label="Flow/sec")
        p2, = par1.plot(data[0], data[2], "r-", label="Cpu Idle")
        p3, = par2.plot(data[0], data[3], "g-", label="Ping Delay")

        host.set_xlim(0, 60)
        # host.set_ylim(0, 2000)
        # par1.set_ylim(0, 105)
        # par2.set_ylim(0, 200)
        x_major_locator=MultipleLocator(1)
        ax=plt.gca()
        ax.xaxis.set_major_locator(x_major_locator)
        # host.set_title("%s OSPF Flow boost rate-nss-ecxs-<redacted-ip>_84683" % (self.spirent_adv_expected), fontsize=35)
        host.set_title("%s BGP Flow rate-%s-%s" % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version), fontsize=35)
        # host.set_title("%s BGP Flow boost rate-%s-%s" % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version), fontsize=35)
        host.set_xlabel("Second", fontsize=35)
        host.set_ylabel("Flow/sec", fontsize=35)
        par1.set_ylabel("Cpu Idle", fontsize=35)
        par2.set_ylabel("Ping Delay", fontsize=35)

        host.yaxis.label.set_color(p1.get_color())
        par1.yaxis.label.set_color(p2.get_color())
        par2.yaxis.label.set_color(p3.get_color())

        tkw = dict(size=3, width=1)
        host.tick_params(axis='y', colors=p1.get_color(), labelsize=25, **tkw)
        par1.tick_params(axis='y', colors=p2.get_color(), labelsize=25, **tkw)
        par2.tick_params(axis='y', colors=p3.get_color(), labelsize=25, **tkw)
        host.tick_params(axis='x', labelsize=25, **tkw)
        lines = [p1, p2, p3]
        host.legend(lines, [l.get_label() for l in lines], fontsize=35)
        # plt.show()
        plt.tight_layout()
        # fig.savefig('%s OSPF boost-nss-ecxs-<redacted-ip>_84683_1.png' % (self.spirent_adv_expected))
        fig.savefig('%s BGP-%s-%s.png' % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version))
        # fig.savefig('%s BGP boost-%s-%s.png' % (self.spirent_adv_expected, self.sps[0]['name'], vxoa_version))

    def tearDown(self):
        self.acl_name = "anyacl"
        self.acl_name1 = "anyacl1"
        self.acl_name2 = "anyacl2"
        self.acl1 = "defacl"
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.spsessions[0].execute(("no subnet 0.0.0.0/0"))
            self.spsessions[1].execute(("no subnet 0.0.0.0/0"))
            self.spsessions[2].execute(("no subnet 0.0.0.0/0"))
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                sess.execute('bgp disable')
            self.step.genStep('Restore all settings.')
            self.step.genStep('Stop device to disable Spirent BGP')
            self.stc.perform('deviceStop')
            self.stc.sleep(10)
            self.step.genStep("Release the ports.")
            self.stc.perform('detachPorts')
            time.sleep(15)
            self.stc.apply()
            self.stc.sleep(15)
            self.step.genStep("Release the ports, disconnect from the chassis' and reset the in-memory configuration.")
            self.stc.perform('chassisDisconnectAll')
            self.stc.perform('resetConfig')
            self.step.genStep("Wait for 90s, release the avalanche ports.")
            time.sleep(90)
            self.win_sessions[0].close()
            # self.deleteAppDefinition()
            if self.beyond_87:
                # Set hub
                self.step.genStep("Restore all appliances to Role Mesh.")
                postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 0})
            cmd = ["no access-list %s" % self.acl_name,
                   "no access-list %s" % self.acl_name1,
                   "no access-list %s" % self.acl_name2,
                   "no access-list %s" % self.acl1]
            list(map(lambda x: self.spsessions[0].execute(x), cmd))
            list(map(lambda x: self.spsessions[1].execute(x), cmd))
            list(map(lambda x: self.spsessions[2].execute(x), cmd))
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



