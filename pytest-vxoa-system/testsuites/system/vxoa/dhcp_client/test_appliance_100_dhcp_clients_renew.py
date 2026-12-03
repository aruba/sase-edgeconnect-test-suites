import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_appliance_100_dhcp_clients_renew,
    pytest.mark.skip()
]
class TestApplianceSupport100DHCPClientsRenew(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49899:With 100 WAN DHCP Clients configured on appliance,
    verify that there is no CPU spike or memory leak when the IP addresses are renewed / released and re-requested
    author: Roxanne
    """
    def init(self):
        self.vxa_wan0_router = "%s1" % (re.findall(r'.*\.', self.vxa_wan0)[0])
        self.vxb_wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])
        self.wan0_router = [self.vxa_wan0_router, self.vxb_wan0_router]
        self.wan0_ips = [self.vxa_wan0, self.vxb_wan0]
        self.wan0_vlan = [self.vxa_wan0_vlan, self.vxb_wan0_vlan]
        self.vxa_wan0_vlan_group = []
        self.vxb_wan0_vlan_group = []
        self.wm1_eth1_vlan_group = []
        self.wm1_eth2_vlan_group = []
        self.new_labels = []
        self.port = ['2401', '2011']
        self.acl_name = ["acl_0", "acl_1"]
        self.max_num = 100

    def test_appliance_100_dhcp_clients_renew(self):
        self.configVlanSubInterfaces()
        #self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
        self.configVlanOnWanem()
        self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0_vlan_group[0], self.vxb_wan0_vlan_group[0])
        self.enableDHCP()
        self.verifyDHCPClientProcessIsStarted()

        self.step.genStep("Verify IP allocation")
        for i in range(2):
            for j in range(self.max_num):
                if i == 0:
                    self.verifyIPAllocation(self.spsessions[0], 'wan0.%s' % (120+j), self.vxa_wan0_vlan_group[j])
                    time.sleep(5)
                else:
                    self.verifyIPAllocation(self.spsessions[1], 'wan0.%s' % (120+j), self.vxb_wan0_vlan_group[j])
                    time.sleep(5)

        self.addInterfaceLabels(self.max_num)
        self.configLabelsOnSP()
        self.createOverlay()

        self.step.genStep("Send flows from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port[0])

        # self.verifyFlow()
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])

        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port[1])

        self.changeStaticDeployment()
        # self.verifyFlow()

    def changeStaticDeployment(self):
        self.step.genStep("Change dhcp to static")
        for i in range(2):
            self.spsessions[i].execute("no system router rtr3")
            time.sleep(2)
            self.spsessions[i].execute("system router rtr3 create interface wan0 wan", timeout=60)
            self.spsessions[i].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" %
                                       (self.wan0_ips[i], self.wan0_router[i]))
            for j in range(self.max_num):
                wan0_vlan = "10.%s.%s" % (120 + j, self.wan0_vlan[i].split(".")[2] + "." + self.wan0_vlan[i].split(".")[3])
                if i == 0:
                    self.vxa_wan0_vlan_group.append(wan0_vlan)
                else:
                    self.vxb_wan0_vlan_group.append(wan0_vlan)

                wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', wan0_vlan)[0]
                self.spsessions[i].execute(
                    "system router rtr3 ip %s /24 nexthop %s vlan %s" % (wan0_vlan, wan0_vlan_nexthp, 120+j))

    def configVlanSubInterfaces(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliance.")
        #ip: <redacted-ip>-<redacted-ip>
        #ip: <redacted-ip>-<redacted-ip>
        for i in range(2):
            for j in range(self.max_num):
                wan0_vlan = "10.%s.%s" % (120+j, self.wan0_vlan[i].split(".")[2] + "." + self.wan0_vlan[i].split(".")[3])
                if i == 0:
                    self.vxa_wan0_vlan_group.append(wan0_vlan)
                else:
                    self.vxb_wan0_vlan_group.append(wan0_vlan)

                wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', wan0_vlan)[0]
                self.spsessions[i].execute(
                    "system router rtr3 ip %s /24 nexthop %s vlan %s" % (wan0_vlan, wan0_vlan_nexthp, 120+j))

    def configVlanOnWanem(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on WANEM1.")
        for i in range(2):
            for j in range(self.max_num):
                # ip link add link eth1 name eth1.120 type vlan id 120
                self.wanemsessions[0].execute("ip link add link eth%s name eth%s.%s type vlan id %s" % (i+1, i+1, 120+j, 120+j))
                # ifconfig eth1.120 <redacted-ip>/24
                if i == 0:
                    wan0_vlan = "10.%s.%s" % (120+j, self.wm1_eth1.split(".")[2] + "." + self.wm1_eth1.split(".")[3])
                    self.wm1_eth1_vlan_group.append(wan0_vlan)
                else:
                    wan0_vlan = "10.%s.%s" % (120+j, self.wm1_eth2.split(".")[2] + "." + self.wm1_eth2.split(".")[3])
                    self.wm1_eth2_vlan_group.append(wan0_vlan)
                self.wanemsessions[0].execute("ifconfig eth%s.%s %s/24" % (i + 1, 120 + j, wan0_vlan))

    def enableDHCP(self):
        self.step.genStep("Configure all wan sub-interfaces as DHCP Clients on ECVA and ECVB")
        for i in range(2):
            self.spsessions[i].execute("no system router rtr3")
            time.sleep(2)
            self.spsessions[i].execute("system router rtr3 create interface wan0 wan", timeout=60)
            if i == 0:
                self.spsessions[i].execute(
                    "system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxa_wan0, self.vxa_wan0_router), timeout=60)
            else:
                self.spsessions[i].execute(
                    "system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.vxb_wan0_router), timeout=60)

            for j in range(self.max_num):
                self.spsessions[i].execute('system router rtr3 dhcp vlan %s security-mode 0' % (120+j), timeout=60)
                self.spsessions[i].execute('system router rtr3 dhcp vlan %s outbound-max-bw 2000' % (120+j), timeout=60)

        time.sleep(60)

    def verifyDHCPClientProcessIsStarted(self):
        self.step.genStep("Verify DHCP Client process is started for all the wan interfaces")
        for i in range(2):
            response = self.spsessions[i].execute("_spsexec ps aux", timeout=60)
            time.sleep(20)
            for j in range(self.max_num):
                if self.beyond8300:
                    assert_true("dhclient.wan0.%s.leases" % (120 + j) in response)
                else:
                    assert_true("dhclient-wan0.%s.leases" % (120 + j) in response)

                time.sleep(5)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")

        subnet1 = []
        range1_from = []
        range1_to = []
        broadcast_address1 = []

        subnet2 = []
        range2_from = []
        range2_to = []
        broadcast_address2 = []

        for i in range(self.max_num):
            prefix1 = re.findall(r'.*\.', self.wm1_eth1_vlan_group[i])[0]
            subnet1.append('%s0' % prefix1)
            range1_from.append('%s10' % prefix1)
            range1_to.append('%s100' % prefix1)
            broadcast_address1.append('%s255' % prefix1)

        for j in range(self.max_num):
            prefix2 = re.findall(r'.*\.', self.wm1_eth2_vlan_group[j])[0]
            subnet2.append('%s0' % prefix2)
            range2_from.append('%s10' % prefix2)
            range2_to.append('%s100' % prefix2)
            broadcast_address2.append('%s255' % prefix2)

        configure_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "option subnet-mask 255.255.255.0;\n"
            "default-lease-time 50;\n"
            "max-lease-time 50;\n"
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        for i in range(self.max_num):
            content_temp = (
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
                        subnet1[i],
                        range1_from[i], range1_to[i],
                        broadcast_address1[i], self.wm1_eth1_vlan_group[i],
                        subnet2[i],
                        range2_from[i], range2_to[i],
                        broadcast_address2[i], self.wm1_eth2_vlan_group[i]
                    )
            )
            #configure_content = configure_content.__add__(content_temp)
            sess.execute("echo '%s' >> /etc/dhcp/dhcpd.conf" % content_temp)

        sess.execute("service dhcpd restart")

    def restoreVlanOnWanem(self):
        self.step.genStep("Delete WAN sub-interfaces with VLANs on WANEM1.")
        for i in range(2):
            for j in range(self.max_num):
                # ip link delete eth1.120
                self.wanemsessions[0].execute("ip link delete eth%s.%s" % (i + 1, 120 + j))

    def addInterfaceLabels(self, num):
        self.step.genStep("Configure %s WAN Labels from gms" % self.max_num)
        exp_labels = []
        for i in range(num):
            exp_labels.append('Internet%s' % i)
        #exp_labels = ['Internet0', 'Internet1', 'Internet2', 'Internet3', 'Internet100']

        set_labels = {'wan': {}, 'lan': {}}
        for i, label in enumerate(exp_labels):
            set_labels['wan'].update({str(i + 1): {'name': label, 'active': True}})
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.new_labels = exp_labels

        self.gmsrest.pushLabels()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = create_cmd[2].split()[2]
            for j in range(self.max_num):
                sess.execute("system router %s dhcp vlan %s label %s" % (route_name_wan, 120+j, j+1))

                sess.execute("shaper outbound wan max-bandwidth 50000")
                sess.execute("shaper inbound wan max-bandwidth 50000")

    def __deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def createOverlay(self):
        deleteTunnel(self.spsessions)
        self.__deleteAllACLPolicies()
        for i in range(2):
            ol = genRandomChar("alphabet", 8)
            self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
            data = {"name": ol,
                    "match": {"overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"10\":{\"either_port\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (ol, self.port[i])},
                    "useBackupOnBrownout": False,
                    "wanPorts": {"primary": list(map(str, list(range(1, int(self.max_num)+1)))),
                                 "backup": []}}
            self.ol_id = self.gmsrest.addOverlay(data)
            self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Wait for 30 secs.")
        time.sleep(30)

        self.step.genStep(
                "Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=self.max_num + 2)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.gmsrest.renameInterfaceLabels()
            self.__deleteAllACLPolicies()
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.restoreInterfaces(self.spsessions, self.sps)
            self.restoreVlanOnWanem()
            self.stopDHCPServer(self.self.wanemsessions[0])
            self.removeMGMTRouteOnAppliance()
            list(map(lambda x: x.close(), self.spsessions))
            self.wanemsessions[0].close()
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)