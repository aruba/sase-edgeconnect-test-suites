import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers
import ipaddress
import re
import appliancehelper
import UpgradeAppliance
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp


class SystemVxoaDhcpClientTemp(SystemVxoaVRFTemp, DhcpHelpers, FlowsHelpers, object):
    """
    Steps of this template:
    1. DHCP Server is configured on wanem
    2. Configure wan vlan sub-interfaces on appliances
    3. Configure FireWall mode: Stateful, Harden,...
    4. Enable DHCP Client on all the waninterfaces(including sub-interfaces)
    5. Verify the DHCP Client process is started for all the wan interfaces
    6. Initiate DHCP Discover messages
    6. Verify the IP address allocation
    7. Verify renew requests
    8. Configure BIO with the wan labels and firewall modes set
    9. Verify tunnels are up
    10. Send traffic
    11.Verify the lan to wan traffic matching the Overlay adheres to the Firewall settings

    author: Roxanne
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        [s.execute('logging local info') for s in self.spsessions]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga = self.tgs[0]  # Traffic Client A
        self.tgb = self.tgs[1]  # Traffic Server B
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: 0: Allow All, 1: Harden, 2: Stateful, 3: Stateful + SNAT
        self.security_mode = self.security_modes[0]
        self.security_text = self.security_mode_text[0]

        self.dhcp_log = "dhcp.log"
        self.dhclient_log = "dhcient.log"

        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.wm1_eth2 = self.tb_para["WANEM_DPIP2"]
        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]

        self.vxa_wan0 = self.tb_para["SP1_APPIP"]
        self.vxa_wan1 = self.tb_para["SP3_APPIP"]
        self.vxb_wan0 = self.tb_para["SP2_APPIP"]
        logger.info(self.vxb_wan0)
        self.vxb_wan1 = self.tb_para["SP4_APPIP"]

        self.num1 = "1" + self.vxa_wan0.split(".")[1]
        self.vxa_wan0_vlan = "10.%s.%s" % (self.num1, self.vxa_wan0.split(".")[2] + "." + self.vxa_wan0.split(".")[3])
        self.vxa_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxa_wan0_vlan)[0]
        logger.info(self.vxb_wan0)
        self.vxb_wan0_vlan = "10.%s.%s" % (self.num1, self.vxb_wan0.split(".")[2] + "." + self.vxb_wan0.split(".")[3])
        self.vxb_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan0_vlan)[0]

        self.policy = ["append", "replace", "forward", "discard"]

        self.beyond8200 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0367')))
        self.beyond8300 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0369')))
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))
        self.init()
        '''
        if self.beyond9010:
            self.__enableSubnetSharingAndAddLocal()
            self.init()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[2], "lan0", self.seg_id)
    '''

    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id == None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def systemVxoaDhcpClientTemp(self):
        self.configVlanSubInterfaces()
        self.configVlanOnWanem()
        self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0, self.vxa_wan0_vlan, self.vxb_wan0,
                             self.vxb_wan0_vlan)
        self.listenTcpdumpMessage(self.spsessions[0], interface="wan0")
        self.listenTcpdumpMessage(self.spsessions[1], interface="wan0")

        self.step.genStep(
            "Enable DHCP for wan0 and wan0.120, and configure security mode: %s. on vxa" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[0], self.sps[0], 'wan0', 120, self.security_mode)
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("ip link set wan0.120 up")
        applianceShellToCli(self.spsessions[0])
        self.step.genStep(
            "Enable DHCP for wan0 and wan0.10, and configure security mode: %s. on vxb" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("ip link set wan0.10 up")
        applianceShellToCli(self.spsessions[1])

        time.sleep(60)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0.120', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=True)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxa_wan0_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.dhcp_vxa_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0.120', self.vxa_wan0_vlan)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        self.vxa_wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[0], interface="wan0")
        self.vxb_wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan0")

        # log = self.saveDHCPLogOnServer(self.wanemsessions[0])
        # self.verifyDHCPStatusOnServer(self.dhcp_vxa_wan0_ip, self.vxa_wan0_mac, log)
        # self.verifyDHCPStatusOnServer(self.dhcp_vxa_wan0_vlan_ip, self.vxa_wan0_mac, log)
        # self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan0_ip, self.vxb_wan0_mac, log)
        # self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan0_vlan_ip, self.vxb_wan0_mac, log)

        # check dhcp messages in client or server may fail, because not every message logged in files.
        # change to use tcpdump to verify dhcp message
        # wan and sub_interface share one tcpdump file
        messages1 = self.stopTcpdump(self.spsessions[0])
        messages2 = self.stopTcpdump(self.spsessions[1])
        self.verifyDhcpMessageWithTcpDump(messages1, self.dhcp_vxa_wan0_ip)
        self.verifyDhcpMessageWithTcpDump(messages1, self.dhcp_vxa_wan0_vlan_ip)
        self.verifyDhcpMessageWithTcpDump(messages2, self.dhcp_vxb_wan0_ip)
        self.verifyDhcpMessageWithTcpDump(messages2, self.dhcp_vxb_wan0_vlan_ip)

        self.configLabelsOnSP()
        self.createOverlay()

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ['2401'], number=4)
        time.sleep(10)

        self.verifyFlow()

    def getGatewayOnAppliance(self, spsession=None):
        route_lines = spsession.execute("show ip route").splitlines()
        if "deprecated" in route_lines[0]:
            route_lines = spsession.execute("show management route").splitlines()
        for route in route_lines:
            if route.startswith("default") and "mgmt0" in route:
                fields = route.split()
                return fields[2]
        return ""

    def configVlanSubInterfaces(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliances.")
        # appliance A wan0: vlan 120
        self.vxa_wan0_vlan = "10.120.%s" % (self.vxa_wan0.split(".")[2] + "." + self.vxa_wan0.split(".")[3])
        self.vxa_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxa_wan0_vlan)[0]
        self.spsessions[0].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan 120" % (self.vxa_wan0_vlan, self.vxa_wan0_vlan_nexthp))
        self.spsessions[0].execute("no interface wan0.120 shutdown")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("ip link set wan0.120 up")
        applianceShellToCli(self.spsessions[0])
        # appliance B wan0: vlan 10
        self.spsessions[1].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan 10" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp))
        self.spsessions[1].execute("no interface wan0.10 shutdown")
        applianceCliToShell(self.spsessions[1])
        self.spsessions[1].execute("ip link set wan0.10 up")
        applianceShellToCli(self.spsessions[1])

    def configVlanOnWanem(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("ip link add link eth1 name eth1.120 type vlan id 120")
        self.wanemsessions[0].execute(("ifconfig eth1.120 " + lab_credentials.get('ip_2284') + "/24"))

    def verifyIPAllocation(self, sess, interface, ipaddr):
        dhcp_ip = ""
        for i in range(10):
            response = sess.execute("show interface %s" % interface, timeout=60)
            dhcp_ips = re.findall(r'(?:IP|IPv4) address:\s+(\S+)', response)
            if len(dhcp_ips) > 0:
                dhcp_ip = dhcp_ips[0]
                break
            else:
                time.sleep(5)
        # if specify mac with a static ip, then assert equal, else assert in valid range
        # assert_true(ipaddr == dhcp_ip)
        subnet = re.findall(r'.*\.', ipaddr)[0] + '0'
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(subnet + '/24')))
        return dhcp_ip

    def verifyWanInterfacesActAsDHCPClient(self, sess, interface, ipaddr):
        # "show interfaces <sub-interface> configured" is not supported,
        # bug:48438 DHCP Client: With DHCP Client enabled on WAN0 interface,
        # "show interfaces wan0 configured" output shows that WAN0 is not configured as client.
        # response = sess.execute("show interfaces %s configured" % interface)
        # dhcp_enabled = re.findall(r'DHCP:\s+(\S+)', response)[0]
        # assert_true(dhcp_enabled == "yes")
        response = sess.execute("show system")
        dhcp_ip = re.findall(r'IP Address \(%s\):\s+([.0-9]+).*dhcp' % interface, response)[0]
        subnet = re.findall(r'.*\.', ipaddr)[0] + '0'
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(subnet + '/24')))

    def verifyIPAllocationOnTG(self, tg, interfaceNO, ipaddr):
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        dhcp_ip = re.findall(r'inet (.*)  netmask', response)[0]
        subnet = re.findall(r'.*\.', ipaddr)[0] + '0'
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(subnet + '/24')))
        self.step.genInfo("Get Dynamic IP: %s" % dhcp_ip)
        return dhcp_ip

    def createOverlay(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][1]]},
                "useBackupOnBrownout": False,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 30 secs.")
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 3, loops=30, interval=15, passthroughinclude=False)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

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
            # system router rtr3 dhcp vlan 0 label mpls
            sess.execute("system router %s dhcp vlan 0 label %s" % (
                route_name_wan[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

    def verifyDHCPClientProcessIsStarted(self, sess, interface, isStarted=True):
        self.step.genStep("Verify DHCP Client process is started for all the wan interfaces")
        response = sess.execute("_spsexec ps aux", timeout=60)
        if self.beyond8300:
            file_name = "dhclient.%s.leases" % interface
        else:
            file_name = "dhclient-%s.leases" % interface

        if isStarted:
            assert_true(file_name in response)
        else:
            assert_true(file_name not in response)

    def writeDHCPLogOnServer(self, sess):
        self.step.genStep("Listen current DHCP log on server")
        sess.execute("nohup tail -f /var/log/messages|grep -i dhcp > %s &" % self.dhcp_log)

    def writeDHCPLogOnClient(self, sess):
        self.step.genStep("Listen current DHCP log on client")
        applianceCliToShell(sess)
        # sess.execute("nohup tail -n 150 -f /var/log/messages|grep -i dhclient > %s &" % self.dhclient_log) #-n 40 with -n 80
        sess.execute("nohup tail -n 40 -f /var/log/messages|grep -i dhcp > %s &" % self.dhclient_log)
        applianceShellToCli(sess)

    def saveDHCPLogOnServer(self, sess):
        sess.execute("killall -9 tail")
        log = sess.execute("cat %s" % self.dhcp_log)
        self.step.genInfo(log)
        sess.execute("rm -f %s" % self.dhcp_log)
        return log

    def saveDHCPLogOnClient(self, sess):
        applianceCliToShell(sess)
        sess.execute("killall -9 tail")
        log = sess.execute("cat %s" % self.dhclient_log)
        self.step.genInfo(log)
        sess.execute("rm -f %s" % self.dhclient_log)
        applianceShellToCli(sess)
        return log

    def verifyDHCPStatusOnServer(self, offered_ip, mac, log):
        self.step.genStep("Verify DHCP status on server")
        mac = mac.lower()
        self.step.genInfo("DHCPDISCOVER from %s" % mac)
        self.step.genInfo("DHCPOFFER on %s to %s" % (offered_ip, mac))
        self.step.genInfo("DHCPREQUEST for %s " % offered_ip)
        self.step.genInfo("DHCPACK on %s to %s" % (offered_ip, mac))

        # DHCPDISCOVER from 00:0c:29:7e:65:93 via eth2
        # DHCPOFFER on <redacted-ip> to 00:0c:29:7e:65:93 via eth2
        # DHCPREQUEST for <redacted-ip> from 00:0c:29:0c:f2:7d via eth2
        # DHCPACK on <redacted-ip> to 00:0c:29:0c:f2:7d via eth2

        flag1 = flag2 = flag3 = flag4 = False

        if "DHCPDISCOVER from %s" % mac in log:
            flag1 = True
        if "DHCPOFFER on %s to %s" % (offered_ip, mac) in log:
            flag2 = True
        if "DHCPREQUEST for %s " % offered_ip in log:
            flag3 = True
        if "DHCPACK on %s" % offered_ip in log:
            flag4 = True

        assert_true(flag1 or flag2 or flag3 or flag4)

    def listenTcpdumpMessage(self, session, interface):
        self.step.genStep("Start Listen DHCP messaegs by Tcpdump")
        self.tcpdump_client_log = "tcpdumpdhcp.cap"
        applianceCliToShell(session)
        # tcpdump -i wan0 -s 0 -c 10 udp and port 67 and port 68 -vv
        session.execute(
            "tcpdump -i %s -s 0 -w ~/%s -c 20 udp and port 67 and port 68 &" % (interface, self.tcpdump_client_log))
        applianceShellToCli(session)

    def stopTcpdump(self, session):
        self.step.genStep("Stop Listen DHCP messaegs by Tcpdump")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        result = session.execute("tcpdump -r %s -vvv" % self.tcpdump_client_log)
        session.execute("rm -rf %s" % self.tcpdump_client_log)
        applianceShellToCli(session)
        return result

    def verifyDhcpMessageWithTcpDump(self, messages, offered_ip):
        """
        verify dhcp messages with tcpdump
        :param messages: tcpdump file
        :param offered_ip: verify offered_ip in each dhcp messages
        :return:
        """
        self.step.genStep("Verify DHCP messaegs based on %s: Discover, Offer, Request, Ack" % offered_ip)
        discover_ips = []
        offer_ips = []
        request_ips = []
        ack_ips = []

        if self.beyond8200:
            detail_all = messages.split('proto UDP')
            for detail in detail_all:
                if re.findall("(DHCP-Message (Option 53|\(53\)), length 1: Disover)", detail):
                    if re.findall("(Requested-IP (Option 50|\(50\)), length 4: (.*))", detail):
                        ips = re.findall("(Requested-IP (Option 50|\(50\)), length 4: (.*))", detail)[0][2].rstrip()
                        discover_ips.append(ips)

                if re.findall("(DHCP-Message (Option 53|\(53\)), length 1: Offer)", detail):
                    if re.findall("Your-IP (.*)", detail):
                        ips = re.findall("Your-IP (.*)", detail)[0].strip()
                        offer_ips.append(ips)

                if re.findall("(DHCP-Message (Option 53|\(53\)), length 1: Request)", detail):
                    if re.findall("(Requested-IP (Option 50|\(50\)), length 4: (.*))", detail):
                        ips = re.findall("(Requested-IP (Option 50|\(50\)), length 4: (.*))", detail)[0][2].rstrip()
                        request_ips.append(ips)

                if re.findall("(DHCP-Message (Option 53|\(53\)), length 1: ACK)", detail):
                    if re.findall("Your-IP (.*)", detail):
                        ips = re.findall("Your-IP (.*)", detail)[0].strip()
                        ack_ips.append(ips)

        else:
            detail_all = messages.split('proto: UDP')
            for detail in detail_all:
                if re.findall("DHCP:DISCOVER", detail):
                    # <redacted-ip> found tcpdump messages sometimes no RQ info under Discover
                    # ips = re.findall("RQ:(.*)", detail)[0].strip()
                    # discover_ips.append(ips)
                    self.step.genInfo("Discover message sent")

                if re.findall("DHCP:OFFER", detail):
                    ips = re.findall("Your IP: (.*)", detail)[0].strip()
                    offer_ips.append(ips)

                if re.findall("DHCP:REQUEST", detail):
                    ips = re.findall("RQ:(.*)", detail)[0].strip()
                    request_ips.append(ips)

                if re.findall("DHCP:ACK", detail):
                    ips = re.findall("Your IP: (.*)", detail)[0].strip()
                    ack_ips.append(ips)

        # assert_true(offered_ip in discover_ips)
        # assert_true(offered_ip in offer_ips)
        assert_true(offered_ip in request_ips)
        assert_true(offered_ip in ack_ips)

        # self.step.genInfo("Discover message sent by: %s" % offered_ip)
        # self.step.genInfo("Offer message replied")
        self.step.genInfo("Request message sent by: %s" % offered_ip)
        self.step.genInfo("ACK message replied")

    def verifyDHClientStatus(self, interface, offered_ip, log):
        self.step.genStep("Verify dhclient status on appliance")
        assert_true(("DHCPDISCOVER on %s to 255.255.255.255 port 67") % interface in log)
        assert_true("DHCPOFFER" in log)
        assert_true("bound to %s -- renewal" % offered_ip in log)
        if self.beyond8200:
            assert_true(("DHCPREQUEST for %s on %s to 255.255.255.255 port 67") % (offered_ip, interface) in log)
        else:
            assert_true(("DHCPREQUEST on %s to 255.255.255.255 port 67") % interface in log)

    def verifyDHCPLogOnAppliance(self, sess, interface, offered_ip):
        self.step.genStep("Verify DHCP log on appliance")
        applianceCliToShell(sess)
        response = sess.execute("cat /var/log/messages|grep dhclient")
        """ 
        DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 6
        DHCPOFFER from <redacted-ip>
        DHCPREQUEST on wan0 to 255.255.255.255 port 67
        DHCPACK from <redacted-ip>
        bound to <redacted-ip> -- renewal in 140 seconds.

        <redacted-ip>
        DHCPDISCOVER on wan0 to 255.255.255.255 port 67 interval 6
        DHCPOFFER of <redacted-ip> from <redacted-ip>
        DHCPREQUEST for <redacted-ip> on wan0 to 255.255.255.255 port 67
        DHCPACK of <redacted-ip> from <redacted-ip>
        bound to <redacted-ip> -- renewal in 45 seconds.

        """
        applianceShellToCli(sess)
        assert_true(("DHCPDISCOVER on %s to 255.255.255.255 port 67") % interface in response)
        assert_true("DHCPOFFER" in response)
        assert_true("bound to %s -- renewal" % offered_ip in response)
        if self.beyond8200:
            assert_true(("DHCPREQUEST for %s on %s to 255.255.255.255 port 67") % (offered_ip, interface) in response)
        else:
            assert_true(("DHCPREQUEST on %s to 255.255.255.255 port 67") % interface in response)

    def verifyLeaseFile(self, sess, interface):
        self.step.genStep("Verify lease file is updated with the Lease timer")
        """ 
                lease {
                  interface "wan0";
                  fixed-address <redacted-ip>;
                  option subnet-mask 255.255.255.0;
                  option dhcp-lease-time 300;
                  option routers <redacted-ip>;
                  option dhcp-message-type 5;
                  option dhcp-server-identifier <redacted-ip>;
                  option domain-name-servers <redacted-ip>;
                  option broadcast-address <redacted-ip>;
                  option ntp-servers <redacted-ip>;
                  renew 0 2019/4/28 03:25:12;
                  rebind 0 2019/4/28 03:27:03;
                  expire 0 2019/4/28 03:27:41;
                }
                lease {
                  interface "wan0";
                  fixed-address <redacted-ip>;
                  option subnet-mask 255.255.255.0;
                  option routers <redacted-ip>;
                  option dhcp-lease-time 300;
                  option dhcp-message-type 5;
                  option domain-name-servers <redacted-ip>;
                  option dhcp-server-identifier <redacted-ip>;
                  option ntp-servers <redacted-ip>;
                  option broadcast-address <redacted-ip>;
                  renew 0 2019/4/28 07:17:57;
                  rebind 0 2019/4/28 07:20:02;
                  expire 0 2019/4/28 07:20:40;
                }

                rebind 0 2019/4/28 07:20:02;
                rebind 0 2019/4/28 07:22:19;
                """
        applianceCliToShell(sess)
        if self.beyond8300:
            cmd = "cat /var/lib/dhclient/dhclient.%s.leases|grep rebind" % interface
        else:
            cmd = "cat /var/run/dhclient-%s.leases|grep rebind" % interface
        response = sess.execute(cmd)
        lines = response.splitlines()
        if len(lines) == 1:
            self.step.genInfo("wait 150s")
            time.sleep(150)
            response = sess.execute(cmd)
        applianceShellToCli(sess)
        assert_true(len(response.splitlines()) > 1)

    def getApplianceInterfaceMacAddress(self, sess, interface="wan0"):
        pattern = r"HW address\:\s*((([0-9A-Fa-f]{2}[:-]){5})[0-9A-Fa-f]{2})"
        response = sess.execute("show interface %s" % interface)
        resp = re.compile(pattern)
        mac = resp.search(response).group(1)
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2, ip_addr3, ip_addr4):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore9, 10.19.206.1. <redacted-ip>, <redacted-ip>, <redacted-ip>
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        prefix2 = re.findall(r'.*\.', ip_addr2)[0]
        subnet2 = '%s0' % prefix2
        range2_from = '%s10' % prefix2
        range2_to = '%s100' % prefix2
        broadcast_address2 = '%s255' % prefix2
        router2 = '%s1' % prefix2

        prefix3 = re.findall(r'.*\.', ip_addr3)[0]
        subnet3 = '%s0' % prefix3
        range3_from = '%s10' % prefix3
        range3_to = '%s100' % prefix3
        broadcast_address3 = '%s255' % prefix3
        router3 = '%s1' % prefix3

        prefix4 = re.findall(r'.*\.', ip_addr4)[0]
        subnet4 = '%s0' % prefix4
        range4_from = '%s10' % prefix4
        range4_to = '%s100' % prefix4
        broadcast_address4 = '%s255' % prefix4
        router4 = '%s1' % prefix4

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "option subnet-mask 255.255.255.0;\n"
                "default-lease-time 300;\n"
                "max-lease-time 300;\n"
                "subnet %s netmask 255.255.255.0 {\n"
                "range %s %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "}\n"
                "subnet %s netmask 255.255.255.0 {\n"
                "range %s %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "}\n"
                "subnet %s netmask 255.255.255.0 {\n"
                "range %s %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "}\n"
                "subnet %s netmask 255.255.255.0 {\n"
                "range %s %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "}\n"

                % (
                    subnet1,
                    range1_from, range1_to,
                    broadcast_address1, router1,

                    subnet2,
                    range2_from, range2_to,
                    broadcast_address2, router2,

                    subnet3,
                    range3_from, range3_to,
                    broadcast_address3, router3,

                    subnet4,
                    range4_from, range4_to,
                    broadcast_address4, router4,

                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        sess.execute("service dhcpd stop")
        # sess.execute("rm -f %s" % self.dhcp_log)

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route on appliance.")
        data = {"mgmt": []}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[0])
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[1])

    def verifyFlow(self):
        details = self.getFlowDetailRest(self.tga['datapath_ip'], self.tgb['datapath_ip'], "2401", self.sps[0])[
            'General']
        act_priority = details['Route']['Priority in Map']
        if self.beyond8200:
            exp_priority = "20001"
        else:
            exp_priority = "20000"

        self.step.genInfo(
            "Verify flow details-TX Action: Actual: %s, Expected: %s." % (act_priority, exp_priority))
        assert_equal(act_priority, exp_priority)

        # act_sec_action = details['Security']['Action']
        # exp_sec_action = "Allow"
        # self.step.genInfo(
        #   "Verify flow details-Security Action: Actual: %s, Expected: %s." % (act_sec_action, exp_sec_action))
        # assert_equal(act_sec_action, exp_sec_action)

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if
             port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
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

    def setupDHCPRelay(self, interfaceNO, subinterfaceNO, dhcpserver, policy, enabled=True):
        self.step.genStep("Configure DHCP Relay on Lan%s" % interfaceNO)
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")

        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["type"] = "relay"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["dhcpserver"] = dhcpserver
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["option82"] = enabled
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["option82_policy"] = policy

        self.step.genInfo(json_data)
        appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")

    def enableDHCPInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        self.step.genStep("Enable dhcp on tg interface !")
        # tg['tgsess'].execute("ifdown eth%s -v" % interfaceNO)
        tg['tgsess'].execute("pkill dhclient")
        dhcp_msg = tg['tgsess'].execute("dhclient eth%s -v" % interfaceNO)
        # assert_true("DHCPREQUEST on eth%s to 255.255.255.255 port 67" % interfaceNO in dhcp_msg)
        pattern = "DHCPREQUEST for (\d+\.\d+\.\d+\.\d+)"
        matches = re.findall(pattern, dhcp_msg)
        # new fedora dhcp msg format "DHCPREQUEST for <redacted-ip> on eth1 to 255.255.255.255 port 67 (xid=0xabfca45b)"
        assert_true(
            ("DHCPREQUEST for {ip_addr} on eth{int_no} to 255.255.255.255 port 67").format(ip_addr=str(matches[0]),
                                                                                         int_no=interfaceNO) in dhcp_msg)

        assert_true("No DHCPOFFERS received." not in dhcp_msg)

        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def restoreStaticInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
                Modify interface to use static ip configuration
                :param tg: tg connection
                :param interfaceNO: 1: eth1, 2: eth2
                :return:
                """
        self.step.genStep("Restore eth%s on tgb back to static ip configuration." % interfaceNO)
        tg['tgsess'].execute("killall -9 dhclient")
        tg['tgsess'].execute("ifdown eth%s;ifup eth%s" % (interfaceNO, interfaceNO))
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def verifyDHCPRelayConfigurationByCLI(self):
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        applianceCliToShell(self.spsessions[1])
        time.sleep(10)
        response = self.spsessions[1].execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)

        applianceShellToCli(self.spsessions[1])

        for i in range(self.dhcpserver.__len__()):
            assert_true(self.dhcpserver[i] in response)

    def verifyRelayFunctionalityOnClient(self, offered_ip, mac):
        # verify discover, offer, request, ack
        self.step.genStep("From the LAN client initiate DHCP Discover message")
        dhcp_message = self.tgs[1]["tgsess"].execute("/root/dhtest-master/dhtest -i eth1 -m  %s" % mac)
        self.step.genInfo(dhcp_message)
        """
            DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
            DHCP offer received	 - Offered IP : <redacted-ip>
            DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
            DHCP ack received	 - Acquired IP: <redacted-ip>
        """
        assert_true("DHCP discover sent" in dhcp_message)
        assert_true("DHCP offer received" in dhcp_message)
        assert_true("DHCP request sent" in dhcp_message)
        assert_true("DHCP ack received" in dhcp_message)
        assert_true("Offered IP : %s" % offered_ip in dhcp_message)
        assert_true("Acquired IP: %s" % offered_ip in dhcp_message)

    def addRouteOnTG(self):
        self.step.genStep("Add route on tgb for keep connection to your computer. ")
        gateway = self.getGateway(tgsession=self.tgb["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForTg(tgsession=self.tgb["tgsess"], gateway=gateway)

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def getReleaseImageVersion(self, branch):
        url = "http://hq-img-srv/builds/releases/"
        resp = urllib.request.urlretrieve(url)
        with open(resp[0]) as f:
            content = f.readlines()

        patt = re.compile(self.__getVersionRegExString())
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        unique_matches.sort()
        prefix = branch
        if (branch == "trunk"):
            prefix = ("0.0.0.0")

        patt = re.compile(prefix.replace(".", "\\."))
        matchedBuild = None
        for build in unique_matches:
            # find the last entry which matches the prefix
            # that is the latest build for that branch
            if (patt.match(build) is not None):
                # match - remember it
                matchedBuild = build

        if matchedBuild is not None:
            return re.findall(self.__getVersionRegExString(), matchedBuild)[0]
        else:
            raise Exception("Unable to find a matching build...")

    def installAppliance(self, version, sp):
        # self.image_url = "http://hq-img-srv/builds/latest/%s/image-%s.img"
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(sp, version, image_url)

    def checkCurrentGMSVersion(self):
        self.step.genStep("Check current Orchestrator version")
        if self.test_version_gms not in self.orig_version_gms:
            self.upgradeToSpecifiedGMSVersion(self.test_version_gms)

    def upgradeToSpecifiedVersion(self, specified_version):
        self.step.genStep("Install appliance with version %s using upgrade script." % specified_version)
        UpgradeAppliance.main(['', '-t', self.tb, '-b', specified_version])
        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is installed correctly.")
        for i, sess in enumerate(self.spsessions):
            if len(specified_version.split('.')[:]) == 3:
                assert_equal(specified_version, getApplianceVersion(sess, 'first_3d_str'))
            else:
                assert_equal(specified_version, getApplianceVersion(sess))

    def upgradeToSpecifiedGMSVersion(self, specified_version):
        self.step.genStep("Install Orchestrator with version %s using cmd." % specified_version)
        gms = GmsTestGlobals.getGMSHost()
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -v %s >/dev/null" % (
        gms['mgmt_addr'], specified_version)
        os.system(cmd)
        self.getGMSInstallStatus(specified_version)

    def installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        for i, sess in enumerate(self.spsessions):
            self.step.genInfo(
                # sess.execute("image upgrade http://hq-img-srv/builds/latest/image-%s.img" % self.image))
                sess.execute(
                    "image upgrade http://hq-img-srv/builds/releases/%s/image-%s.zip" % (self.image, self.image)))
            self.step.genInfo("Wait for a few minutes.")
            result = session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
            if not result:
                self.step.genInfo(
                    "Upgrade was failed for this reason: %s." % sess.execute("show image status"))
            assert_true(result)
            time.sleep(180)

    def installGMS(self):
        """
        Upgrade orchestrator with specified version using cmd
        """
        self.step.genStep("Install Orchestrator with version %s using cmd." % self.final_version_gms)
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -d -v %s >/dev/null" % (
        self.gms_host['mgmt_addr'], self.final_version_gms)
        os.system(cmd)

    def getGMSInstallStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i + 1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gmssession.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = GmsTestGlobals.getGMSVersion()
            if version in act_version or "GMS Server is up and servicing requests." in response:
                return True
            else:
                continue
        return False

    def restoreVlanOnWanem(self):
        self.step.genStep("Delete WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("ip link delete eth1.120")

    def tearDown(self):
        try:
            # if self.beyond9010:
            # self.delete_segments()
            # self.disable_vrf()
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.restoreInterfaces(self.spsessions, self.sps)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.restoreVlanOnWanem()
            self.stopDHCPServer(self.wanemsessions[0])
            self.stopDHCPServer(self.wanemsessions[1])
            self.removeMGMTRouteOnAppliance()
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

