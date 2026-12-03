import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.Flowlib import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaNonDefaultRouteIpv6Temp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Config labels on WAN, config bonded tunnel on Appliance A and B
    2. Add ACL policy
    3. Send traffic from tga to tgb
    4. Verify flows
    5. Restore all things and stop traffic
    author: shchen
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        self.bonding_policy = None
        self.overlay_name = ""

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")

        #self.tgs_name = ['ospfreg-tga1','ospfreg-tgb1']
        #self.tgs_info = createSpecificTgInfos(self.tgs_name, 'full')

        self.tgs_info = createSpecificTgInfos(['ospfreg-tga1', 'ospfreg-tga2', 'ospfreg-tgb1', 'ospfreg-tgb2'],params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tga2 = self.tgs_info[1]
        self.tgb = self.tgs_info[2]  # Traffic Server B
        self.tgb2 = self.tgs_info[3]

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']

        self.tga1 = self.tb_params['ospfreg-tga1'] #self.tb_params['TG1_DPIP']
        self.tga2 = self.tb_params['ospfreg-tga2'] #self.tb_params['TG2_DPIP']
        self.tgb1 = self.tb_params['ospfreg-tgb1'] #self.tb_params['TG3_DPIP']
        self.tgb2 = self.tb_params['ospfreg-tgb2'] #self.tb_params['TG4_DPIP']

        self.vr1_g1 = self.tb_params['VR1-g1']
        self.vr1_g2 = self.tb_params['VR1-g2']
        self.vr2_g1 = self.tb_params['VR2-g1']
        self.vr2_g2 = self.tb_params['VR2-g2']

        self.vr3_g1 = self.tb_params['VR3-g1']
        self.vr3_g2 = self.tb_params['VR3-g2']
        self.vr3_g3 = self.tb_params['VR3-g3']

        self.vr4_g1 = self.tb_params['VR4-g1']
        self.vr4_g2 = self.tb_params['VR4-g2']
        self.vr4_g3 = self.tb_params['VR4-g3']

        self.vr5_g1 = self.tb_params['VR5-g1']
        self.vr5_g2 = self.tb_params['VR5-g2']

        self.vr6_g1 = self.tb_params['VR6-g1']
        self.vr6_g2 = self.tb_params['VR6-g2']

        self.vr7_g1 = self.tb_params['VR7-g1']
        self.vr7_g2 = self.tb_params['VR7-g2']

        self.vr8_g1 = self.tb_params['VR8-g1']
        self.vr8_g2 = self.tb_params['VR8-g2']

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.isBrownout = True
        self.port = "2481"
        self.acl_name = "AnyTraffic"
        self.overlayType = None
        self.multiCrossConnect = {}
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.init()
        self.connectGms()
        spa_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        spb_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.beyond8210 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def connectGms(self):
        # Config ospfreg-ecva connect with GMS
        orch_mgmt_ip = self.tb_components['orchestrator']['mgmt_addr']
        gms_json = {
            orch_mgmt_ip: {
                "self": orch_mgmt_ip,
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        for session in self.sps:
            ret=appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, session)
            self.step.genInfo(ret)
        #ret = appliancePost(RestURL.GMS_REACHABILITY, gms_json)

    def latest_FlowID_rest(self, ip1, ip2, app=1):
        if app == 1:
            what1=applianceGet(RestURL.FLOWS_test % (ip1, ip2))
        else:
            what1=applianceGet(RestURL.FLOWS_test % (ip1, ip2), other_app="yes")
        self.step.genInfo("what1:" + what1)
        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1
        #detailInfo = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1))
        #self.step.genInfo(json.dumps(detailInfo, indent = 4))

    def getFlowFromSP1(self, server='', client='',subnetExp='', wanroutingExp='',SDWANExp='',internetFlowExp=''):
        if server == '':
            server = self.tga1
        if client == '':
            client = self.tgb1

        self.flowthings = Flowlib()
        max1, seq1 = self.flowthings.latest_FlowID_rest(server, client)
        detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        """
        max1, seq1 = self.latest_FlowID_rest(self.tga1, self.tgb1)
        detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        self.step.genInfo('Supposed to have the flow detail : %s' % detailInfo1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
        """
        if (internetFlowExp != ''):
            InternetFlowInfo = detailInfo1["General"]["Route"]["Internet flow"]
            self.step.genInfo('Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
            assert_true(internetFlowExp in InternetFlowInfo)
        if (SDWANExp != ''):
            SDWANInfo = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
            self.step.genInfo('Internet-Internet-SDWAN Fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
            assert_true(SDWANExp in SDWANInfo)
        if(subnetExp!=''):
            subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
            self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
            assert_true(subnetExp in subnetInfo)
        if(wanroutingExp!=''):
            wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
            self.step.genInfo('General-Route-WAN routing: %s' % wanrouting)
            assert_true(wanroutingExp in wanrouting)

    def sendPingTraffic(self, src_ip="",pIpv6=True):
        if src_ip == "":
            src_ip = self.tgb1
        self.clearFlows()
        self.verifyFlowEmpty()
        if pIpv6:
            self.step.genStep("Ping %s ipv6..."% src_ip)
            self.step.genInfo("src_ip:%s" % src_ip)
            self.tga['tgsess'].execute("nohup ping6 %s -c 30 &" % src_ip)
        else:
            self.step.genStep("Psing %s ipv4..." % src_ip)
            self.tga['tgsess'].execute("nohup ping %s -c 30 &" % src_ip)



    def clearFlows(self):
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(3)

    def verifyFlowEmpty(self):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tga1, self.tgb1, ports=self.port))

    def configACLPolicy(self):
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)
        time.sleep(3)

    def deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def disabledAddLocal(self):
        spa_cmd = ["system auto-subnet add-local-wan disable",
                   "system auto-subnet add-local-lan disable"]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        spb_cmd = ["system auto-subnet add-local-wan disable",
                   "system auto-subnet add-local-lan disable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        time.sleep(30)

    def addLanSiteRoute(self):
        self.step.genStep("Add a Routes to SP2:fddd:1e1a:7f98:127e::/64  nexthop:fddd:1e1a:7f98:1266::f")
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        time.sleep(30)

    def configOverlay(self, data=""):
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()

        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                                "backup": [],
                                }
                    }
        #self.ol_id = self.gmsrest.addOverlay(data)
        #self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2)
        self.noIPSLAInOverlay()

    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - ")
                count2 = response.count("passThrough_")
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count == max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")
    """
    def createTunnels(self):
        # Create maximum tunnels on both ends
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up

        self.step.genStep("Use CLI to create max tunnels using the interfaces.")
        spa_wan0 = self.tb_para['SP1_APPIP']
        spd_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spd_wan1 = self.tb_para['SP4_APPIP']
        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            local_ip = spa_wan1 if i == 0 else spd_wan1
            remote_ip = spd_wan1 if i == 0 else spa_wan1
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
    """

    def noIPSLAInOverlay(self):
        tmp = getGmsRestSession(GmsRestURL.GMS_IPSLA)
        if ("enableIpslaRuleOrchestration" in tmp) == True:
            data = {
                # "enableIpslaRuleOrchestration": False
                "destination": lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0383')),
                "downThreshold": 10,
                "enableIpslaRuleOrchestration": False,
                "interval": 20,
                "keepAliveInterval": 1,
                "type": "ip-monitor",
                "upThreshold": 10
            }
            postGmsRestSession(GmsRestURL.GMS_IPSLA, data)
            time.sleep(80)
            assert_true(("enableIpslaRuleOrchestration" not in tmp),True)
        else:
            pass


    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))


            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def getBondedTunnelID(self):
        ret = self.spsessions[0].execute("show tunnel %s" % self.tunnel_overlay)
        self.bondedTunnelID = re.findall(r'ID:\s+(\S+)', ret)[0]

    def getTunnelID(self, underlay_name):
        ret = self.spsessions[0].execute("show tunnel %s" % underlay_name)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def verifyBondedTunnelDetails(self):
        self.bondedTunnel = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.step.genStep('Get interface tunnel %s configuration' % self.bondedTunnel)
        response = self.spsessions[0].execute("show int tunnel %s" % self.bondedTunnel)
        return response

    def configDeployment(self,maxbw, sp='a'):
        """
        Config deployment on VXOA
        :return:
        """
        deployment = applianceGetByIndex(RestURL.DEPLOYMENT, sp)
        for intf in deployment['modeIfs']:
            if intf['devNum'] == 'rtr3' or intf['devNum'] == 'rtr4':
                intf['applianceIPs'][0]['maxBW']['outbound'] = maxbw
                break
        appliancePostByIndex(RestURL.DEPLOYMENT, deployment, sp)

    def verifyFlowsCount(self, expected, src_ip, dst_ip, loops=10, interval=10, ports=['0']):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        :param expected:
        :param src_ip:
        :param dst_ip:
        :param loops:
        :param interval:
        :param ports:
        :return:
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i+1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def rebootSP(self, sphandle):
        sphandle.execute('config t')
        sphandle.execute('write mem')
        time.sleep(2)
        sphandle.execute.execute('reboot')
        sphandle.execute(" Waiting rebooting .... ")
        time.sleep(120)
        sphandle.execute.close()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genInfo(self.spsessions[0].execute('show version'))
        self.step.genInfo(self.spsessions[1].execute('show version'))

    def abortSendTrafficsByPing(self):
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall ping")
        self.tga['tgsess'].execute("killall ping6")
        self.tgb['tgsess'].execute("killall ping6")

    def abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")
        self.tga['tgsess'].execute("killall ping6")
        self.tgb['tgsess'].execute("killall ping6")

    def clearAllTgInfos(tgs):
        """
        Close the ssh sessions.
        """
        for tg in tgs:
            tg['tgsess'].close()
            del tg['tgsess']
            del tg['datapath_ip']
            del tg['datapath_if']
            # del tg['app_ip']
            if hasattr(tg, 'app_ip'):
                del tg['app_ip']

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        self.configOverlay()
        self.sendPingTraffic()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.noIPSLAInOverlay()
            time.sleep(30)
            subnet_data = {
                "ipv4": [
                    (lab_credentials.get('ip_2899') + "/16"),
                    (lab_credentials.get('ip_3021') + "/16"),

                ],
                "ipv6": [
                    (lab_credentials.get('ip6_0836') + "/16")
                ],
                "nonDefaultRoutes": "false"
            }
            res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)

            self.abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            spa_cmd = ["no rtmap default_rtmap_to_subsh 1",
                       ("no subnet ::/0 nexthop " + lab_credentials.get('ip6_0851')),
                       "no subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr5_g2),
                       "no subnet %s nexthop %s" % (self.sp2Lan0_with_zero, self.vr5_g2),
                       "no interface wan0 shutdown",
                       "no interface wan1 shutdown",
                       "system auto-subnet add-local-wan enable",
                       "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

            spb_cmd = ["no rtmap default_rtmap_to_subsh 1",
                       ("no subnet ::/0 nexthop " + lab_credentials.get('ip6_0853')),
                       "no subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                       "no subnet %s nexthop %s" % (self.sp2Lan0_with_zero, self.vr3_g1),
                       "no interface wan0 shutdown",
                       "no interface wan1 shutdown",
                       "system auto-subnet add-local-wan enable",
                       "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            subnet = {
                "prefix": {

                }
            }
            res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[0])
            res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[1])
            self.deleteAllACLPolicies()
            self.clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)