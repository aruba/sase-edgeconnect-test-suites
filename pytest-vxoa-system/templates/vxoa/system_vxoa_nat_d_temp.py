# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

class SystemVxoaNatDTemp(FlowsHelpers, TestCase):
    """
    Steps of this template:
    1) Enable NAT Flag
    2) Configure NAT rule on VR
    3) Create IPSec UDP Tunnel
    4) Verify tunnel built with new discovered ip address
    5) Change NAT rule on VR
    6) Verify tunnel rebuilt with new discovered ip address
    7) Send traffic
    8) Verify flow details

    author: Roxanne
    """
    def init(self):
        pass

    def init_sp(self):
        self.sps_name = ['regnatd-ecva1', 'regnatd-ecvb1', 'regnatd-ecvb2']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b1')][0]['id']
        self.b2_ne = [x for x in appliances if x['hostName'].endswith('b2')][0]['id']

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init_sp()
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createSpecificTgInfos(['regnatd-tga1', 'regnatd-tgb1'], params_match_rule='full')
        self.vrs_name = ['regnatd-vr1', 'regnatd-vr2', 'regnatd-vr3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.gmsrest = GmsRest()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.flowsCli = FlowsCli()
        self.mode = "ipsec_udp"
        self.port = 12000

        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[1]
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[1]

        self.isHA = False
        self.cross = False
        self.loop = int(self.drive_data['loop'][0])

        self.init()

    def systemVxoaNatTDtemp(self):
        self.restoreNATRuleOnVR()
        self.enableNATFlagUnderDeployment()
        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None, self.tb_para['ecvb1-wan0-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None, self.tb_para['ecvb1-wan1-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None, self.tb_para['ecva1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None, self.tb_para['ecva1-wan1-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip'])

        self.step.genStep("Change the NAT IP address on router VR2 ")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], self.tb_para['ecvb1-wan0-nat-ip'], self.tb_para['ecvb1-wan0-nat-ip2'], change=True)

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip2'])

        self.sendTraffic()
        self.verifyFlow()
        self.abortTraffic()

        self.step.genStep("Change the NAT IP address on router VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], self.tb_para['ecvb1-wan1-nat-ip'], self.tb_para['ecvb1-wan1-nat-ip2'], change=True)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip2'])

        self.restoreDeployment()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[1].split()[2], create_cmd[2].split()[2]]
            # rtr2-wan0, rtr3-wan1
            wan_ips = [create_cmd[1].split()[4], create_cmd[2].split()[4]]
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 4000")
            sess.execute("shaper inbound wan max-bandwidth 4000")

    def getTunnelRemoteIPAndStatus(self, sess, underlay_name):
        tunnel_ip_status = []
        for i in range(15):
            ret = sess.execute("show tunnel %s" % underlay_name)
            if "Unknown Tunnel" in ret:
                time.sleep(10)
                continue
            else:
                tunnel_remote_ip = re.findall(r'Remote IP address:\s+(\S+)', ret)[0]
                status = re.findall(r'Oper:\s+(.*)', ret)[0]
                tunnel_id = re.findall(r'Tunnel ID:\s+(.*)', ret)[0]
                tunnel_ip_status = [tunnel_remote_ip, status, tunnel_id]
        return tunnel_ip_status

    def verifyTunnelChanges(self, sess, tunnel_name, expected_remote_ip):
        """
        verify tunnel changes when nat static route changes in VR, and new tunnel is up
        :param sess: sp[0] or sp[1]
        :param tunnel_name:
        :param expected_remote_ip:
        :return:
        """
        self.step.genStep("Verify tunnel remote ip changes and new tunnel is up")
        tunnel_ip_status = []
        for i in range(30):
            tunnel_ip_status = self.getTunnelRemoteIPAndStatus(sess, tunnel_name)
            if tunnel_ip_status[0] != expected_remote_ip or "Up -" not in tunnel_ip_status[1]:
                time.sleep(10)
                continue
            else: break

        self.step.genInfo("Current tunnel remote ip: %s, status: %s" % (tunnel_ip_status[0], tunnel_ip_status[1]))
        assert_true(tunnel_ip_status[0] == expected_remote_ip)
        assert_true("Up -" in tunnel_ip_status[1])

        return tunnel_ip_status[2]

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1','2'], 'backup': []})
        if self.cross:
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=5, loops=40, interval=20)
        elif self.isHA:
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=4, loops=40, interval=20)
        else:
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.mode)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None:
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['enable'] = True
        manager_data["ipsecUdpGlobalPort"] = 12000
        manager_data["overwriteExistingTunnels"] = True
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def applyOverlay(self, bonding_policy, wan_ports={'primary': ['1', '2'], 'backup': []}):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep('Configure IPSec UDP Tunnel between SP1 and SP2')
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        if self.cross:
            wan_ports.update({'multiCrossConnect': {'Group1': ['1', '2']}})

        ol = {'name': "ipsec_udp_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {
                  "overlayAcl": "{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gmsrest.addOverlay(ol)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        if self.sps_name == ['regnatd-ecva1', 'regnatd-ecvb1', 'regnatd-ecvc']:
            nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecvb1', 'regnatd-ecvc']]]
        elif self.isHA:
            if self.sps_name == ['regnatd-ecva1', 'regnatd-ecva2', 'regnatd-ecvb1', 'regnatd-ecvb2']:
                nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecva2', 'regnatd-ecvb1', 'regnatd-ecvb2']]]
            else:
                nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecvb1', 'regnatd-ecvb2']]]
        else:
            nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecvb1']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)

        time.sleep(90)

    def configureNATRuleOnVR(self, vr_session, static_ip, nat_ip, nat_ip_new, change=False, remove=False):
        vr_session.execute("configure terminal")
        if change:
            cmd = "no ip nat inside source static %s %s" % (static_ip, nat_ip)
            self.step.genInfo(vr_session.execute(cmd))
        action = "no" if remove else ""
        cmd = "%s ip nat inside source static %s %s" % (action, static_ip, nat_ip_new)
        self.step.genInfo(vr_session.execute(cmd))
        self.step.genInfo(vr_session.execute("exit"))
        self.step.genInfo(vr_session.execute("show ip nat translations"))

    def configureNATRuleWithPortOnVR(self, vr_session, static_ip, nat_ip, port1, port2):
        vr_session.execute("configure terminal")
        cmd1 = "no ip nat inside source static %s %s " % (static_ip, nat_ip)
        cmd2 = "ip nat inside source static udp %s %s %s %s" % ( static_ip, port1, nat_ip, port2)
        self.step.genInfo(vr_session.execute(cmd1))
        self.step.genInfo(vr_session.execute(cmd2))
        self.step.genInfo(vr_session.execute("exit"))
        self.step.genInfo(vr_session.execute("show ip nat translations"))

    def changeNATPortOnVR(self, vr_session, static_ip, nat_ip, port):
        vr_session.execute("configure terminal")
        cmd = "no ip nat inside source static %s %s" % (static_ip, nat_ip)
        self.step.genInfo(vr_session.execute(cmd))
        cmd = "ip nat inside source static udp %s %s %s %s" % (static_ip, self.port, nat_ip, port)
        self.step.genInfo(vr_session.execute(cmd))
        self.step.genInfo(vr_session.execute("exit"))
        self.step.genInfo(vr_session.execute("show ip nat translations"))

    def enableNATFlagUnderDeployment(self):
        self.step.genStep("Under deployment page enable NAT flag for wan0 and wan1 interfaces on appliances")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.old_rest1= copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest1['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        old_rest1['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest1['modeIfs'][2]['applianceIPs'][0]['label'] = "2"

        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, self.sps[0])

        old_rest2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.old_rest2 = copy.deepcopy(old_rest2)
        old_rest2['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest2['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        old_rest2['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest2['modeIfs'][2]['applianceIPs'][0]['label'] = "2"

        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

    def checkRemoteIPAndPort(self, ne, expected_remote_ip):
        dest_port_status = []
        for i in range(20):
            ret = getGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS % ne)
            self.step.genInfo(ret)
            dest_port_status = [ret[list(ret.keys())[0]]["destIpAddress"], ret[list(ret.keys())[0]]["ipsecUdpDport"], ret[list(ret.keys())[0]]["operStatus"]]
            self.step.genInfo("Remote IP:Port expected: %s:%s, actual: %s:%s" % (expected_remote_ip, self.port, dest_port_status[0], dest_port_status[1]))
            if dest_port_status[0] == expected_remote_ip and dest_port_status[1] == int(self.port) and dest_port_status[2] == "Up - Active":
                break
            else:
                time.sleep(10)

        assert_true(dest_port_status[0] == expected_remote_ip)
        assert_true(dest_port_status[1] == self.port)
        assert_true(dest_port_status[2] == "Up - Active")

    def checkNATIPAndPortOnGMS(self, ne, expected_nat_ip, expected_port, sp, tunnel_name):
        """
        check nat ip and port number changes on GMS
        :param ne: appliance ID
        :param expected_nat_ip: expected discovered ip in gms
        :param expected_port: expected discovered port in gms
        :param sp: sp session, to get tunnel real name(e.g:tunnel_777) in appliance
        :param tunnel_name: to get tunnel real name by tunnel name
        :return:
        """
        nat_ip_port_status = []
        for i in range(20):
            tunnel_real_name = self.getTunnelName(sp, tunnel_name)
            ret = postGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS_POST, {"ids": [ne]})
            self.step.genInfo(ret)
            nat_ip_port_status = [ret[ne]['allTunnelState'][tunnel_real_name]['state_bin']['ipsec_nat_addr'],
                                  ret[ne]['allTunnelState'][tunnel_real_name]['state_bin']['ipsec_nat_port'],
                                  ret[ne]['allTunnelState'][tunnel_real_name]['state_bin']['tun_state']]

            self.step.genInfo("Discovered IP:Port expected: %s:%s,  actual: %s:%s" % (
                expected_nat_ip, expected_port, nat_ip_port_status[0], nat_ip_port_status[1]))
            if nat_ip_port_status[0] == expected_nat_ip and nat_ip_port_status[1] == expected_port and nat_ip_port_status[2] == "Up - Active":
                break
            else:
                time.sleep(15)

        assert_true(nat_ip_port_status[0] == expected_nat_ip)
        assert_true(nat_ip_port_status[1] == expected_port)
        assert_true(nat_ip_port_status[2] == "Up - Active")

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])

    def restorePort(self):
        self.default_port = "12000"
        self.step.genStep("Restore ipsec udp port to %s" % self.default_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b2_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})

    def restoreNATPortOnVR(self, vr_session, static_ip, nat_ip, port):
        vr_session.execute("configure terminal")
        cmd = "no ip nat inside source static udp %s %s %s %s" % (static_ip, self.port, nat_ip, port)
        self.step.genInfo(vr_session.execute(cmd))
        self.step.genInfo(vr_session.execute("exit"))
        self.step.genInfo(vr_session.execute("show ip nat translations"))

    def getTunnelName(self, spsession, tunnel_name):
        ret = spsession.execute("show tunnel %s" % tunnel_name)
        name = re.findall("%s\((.*\))" % tunnel_name, ret)[0].split(")")[0]
        return name

    def sendTraffic(self):
        self.step.genStep("Send ping traffic from tga to tgb.")
        self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tgs[1]['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('killall -9 ping')

    def verifyFlow(self):
        details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], "0", self.sps[0])['General']['Route']
        if 'Priority in Map (ACL)' in details:
            act_priority = details['Priority in Map (ACL)']
            exp_priority = '20001'
        else:
            act_priority = details['Priority in Map']
            exp_priority = '20000'
        self.step.genInfo("Verify flow details-Priority: Actual: %s, Expected: %s." % (act_priority, exp_priority))
        assert_true(exp_priority in act_priority)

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

    def configureLabel(self):
        pass

    def configureHA(self):
        self.step.genStep('Configure HA on appliance B1 and B2')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b2_ne, {"overlaySettings": {"ipsecUdpPort": "10004", "isUserDefinedIPSecUDPPort": True}})

        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        b2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b2_ne)

        b_deployment['sysConfig']['haIf'] = "lan1"
        b2_deployment['sysConfig']['haIf'] = 'lan1'

        b_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2864')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2865')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 104}], "side": "wan"})

        b_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2863')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {}, "haif": True, "zone": 0, "vlan": 103}], "side": "lan"})

        b2_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2865')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {},
             "haif": True, "zone": 0, "vlan": 104}], "side": "lan"})
        b2_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2862')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2863')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 103}], "side": "wan"})

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b2_ne, b2_deployment)

        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": self.b_ne, "haIf": "lan1"}, {"nePk": self.b2_ne, "haIf": "lan1"}],
                  "subnet": (lab_credentials.get('ip_2853') + "/24"), "mask": 30, "vlanStart": 100}})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def restoreNATRuleOnVR(self):
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip2'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None,
                                  self.tb_para['ecva1-wan1-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan1-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip2'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None,
                                  self.tb_para['ecvb1-wan1-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None,
                                  self.tb_para['ecvb1-wan1-nat-ip2'], change=False, remove=True)

        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb2-wan0-ip'], None,
                                  self.tb_para['ecvb2-wan0-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb2-wan1-ip'], None,
                                  self.tb_para['ecvb2-wan1-nat-ip'], change=False, remove=True)

        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva2-wan0-ip'], None,
                                  self.tb_para['ecva2-wan0-nat-ip'], change=False, remove=True)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva2-wan1-ip'], None,
                                  self.tb_para['ecva2-wan1-nat-ip'], change=False, remove=True)

    def removeHA(self):
        b_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                       "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                       "inline": True,"license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "","ecTierBW": 0}},
            "modeIfs":[
            {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan","applianceIPs": [{"ip": (lab_credentials.get('ip_1545')), "mask": "24", "subif": None,"wanNexthop": "", "wanSide": False,
                "lanSide": True, "dhcp": False, "harden": 0,"behindNAT": "none", "label": "", "maxBW": {}, "zone": 0, "comment": ""}]},
            {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1542')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1544')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]},
            {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1547')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1549')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0,"behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0,"comment": ""}]}],"dpRoutes":[]
         }

        b2_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                        "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                        "inline": True,"license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "","ecTierBW": 0}},
            "modeIfs": [
            {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [{"ip": (lab_credentials.get('ip_1546')), "mask": "24", "subif":  None, "wanNexthop": "", "wanSide": False,
                "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {},"zone": 0, "comment": ""}]},
            {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1543')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1544')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {"outbound": "4000"}, "zone": 0,"comment": ""}]},
            {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [{"ip": (lab_credentials.get('ip_1548')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1549')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]}],"dpRoutes":[]
         }

        self.step.genStep('Unconfigure HA')

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b2_ne, b2_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        time.sleep(20)

    def restore(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.abortTraffic()
            self.restore()
            self.restorePort()
            self.restoreDeployment()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.restoreNATRuleOnVR()
            deleteTunnel(self.spsessions)
            clearAllTgInfos(self.tgs)
            clearAllVRInfo(self.vrs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
